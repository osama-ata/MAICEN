
import random
from collections import defaultdict
from sklearn.model_selection import train_test_split
from typing import List, Dict, Any, Tuple

class ClassImbalanceHandler:
    """Handles class imbalance by computing weights and oversampling."""
    def __init__(self, config):
        self.config = config

    def compute_weights(self, anns: List[Dict[str, Any]]) -> Dict[str, float]:
        counts = defaultdict(int)
        for ann in anns:
            for b in ann['boxes']:
                counts[b['class_name']] += 1

        total = sum(counts.values())
        if not counts:
            return {}
            
        weights = {c: total / (len(counts) * cnt) for c, cnt in counts.items()}
        max_w = max(weights.values()) if weights else 1.0
        weights = {k: v/max_w for k, v in weights.items()}

        print("\\n⚖️ Class Weights:")
        for c, w in weights.items():
            print(f"  {c}: {w:.3f} (count: {counts[c]:,})")
        return weights

    def oversample_minority(self, anns: List[Dict[str, Any]], target_ratio: float = 0.5) -> List[Dict[str, Any]]:
        minority = [a for a in anns
                   if any(b['class_name']=='Head' for b in a['boxes'])
                   and not any(b['class_name']=='Helmet' for b in a['boxes'])]
        majority = [a for a in anns if a not in minority]

        if not minority: return anns

        ratio = len(minority) / (len(majority) + 1e-6)
        factor = min(5, max(1, int(target_ratio / ratio)))

        print(f"\\n📈 Oversampling: {len(minority)} minority × {factor}")
        result = majority + minority * factor
        random.shuffle(result)
        return result

class DataSplitter:
    """Splits data into train, val, and test sets with no leakage."""
    def __init__(self, config):
        self.config = config

    def split(self, anns: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
        print(f"\\nSplitting {len(anns)} annotations...")

        dominant = []
        for ann in anns:
            counts = defaultdict(int)
            for b in ann['boxes']:
                counts[b['class_name']] += 1
            dominant.append(max(counts, key=counts.get) if counts else 'Unknown')

        try:
            idx = list(range(len(anns)))
            train_idx, temp_idx = train_test_split(idx, test_size=0.3, stratify=dominant, random_state=42)
            temp_dom = [dominant[i] for i in temp_idx]
            val_idx, test_idx = train_test_split(temp_idx, test_size=0.5, stratify=temp_dom, random_state=42)

            train = [anns[i] for i in train_idx]
            val = [anns[i] for i in val_idx]
            test = [anns[i] for i in test_idx]
        except ValueError: # Fallback if stratify fails (e.g. too few samples)
            print("⚠️ Stratified split failed, falling back to random shuffle")
            random.shuffle(anns)
            n = len(anns)
            train, val, test = anns[:int(n*0.7)], anns[int(n*0.7):int(n*0.85)], anns[int(n*0.85):]

        # Verify no leakage
        train_f = {a['filename'] for a in train}
        val_f = {a['filename'] for a in val}
        test_f = {a['filename'] for a in test}

        assert not (train_f & val_f), "Train-Val leakage!"
        assert not (train_f & test_f), "Train-Test leakage!"
        assert not (val_f & test_f), "Val-Test leakage!"

        print("✅ NO DATA LEAKAGE VERIFIED")
        print(f"  Train: {len(train)}, Val: {len(val)}, Test: {len(test)}")
        return train, val, test
