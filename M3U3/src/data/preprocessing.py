
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import defaultdict
from tqdm import tqdm
from typing import List, Dict, Optional, Any

class PersonLabelHandler:
    """Handles filtering of Person labels."""
    def __init__(self):
        self.removed = 0

    def process(self, ann: Dict[str, Any]) -> Dict[str, Any]:
        orig = len(ann['boxes'])
        ann['boxes'] = [b for b in ann['boxes'] if b['class_name'] != 'Person']
        self.removed += orig - len(ann['boxes'])
        return ann

class AnnotationParser:
    """Parses XML annotations for the dataset."""
    def __init__(self, config):
        self.config = config
        self.annotations = []
        self.statistics = defaultdict(int)

    def parse_xml(self, xml_path: str) -> Optional[Dict[str, Any]]:
        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()

            filename_elem = root.find('filename')
            filename = filename_elem.text if filename_elem is not None else Path(xml_path).stem + '.png'

            size = root.find('size')
            width, height = 416, 416
            if size is not None:
                w, h = size.find('width'), size.find('height')
                if w is not None and w.text: width = int(w.text)
                if h is not None and h.text: height = int(h.text)

            boxes = []
            for obj in root.findall('object'):
                name_elem = obj.find('name')
                if name_elem is None or not name_elem.text: continue

                class_name = name_elem.text.strip().lower()
                normalized = None
                class_id = -1
                
                if 'helmet' in class_name:
                    normalized, class_id = 'Helmet', 0
                elif 'head' in class_name:
                    normalized, class_id = 'Head', 1
                elif 'person' in class_name:
                    normalized, class_id = 'Person', 2
                else:
                    continue

                bndbox = obj.find('bndbox')
                if bndbox is None: continue

                try:
                    xmin = int(float(bndbox.find('xmin').text))
                    ymin = int(float(bndbox.find('ymin').text))
                    xmax = int(float(bndbox.find('xmax').text))
                    ymax = int(float(bndbox.find('ymax').text))

                    if xmin > xmax: xmin, xmax = xmax, xmin
                    if ymin > ymax: ymin, ymax = ymax, ymin

                    if xmax > xmin and ymax > ymin:
                        boxes.append({
                            'class_name': normalized, 'class_id': class_id,
                            'xmin': max(0,xmin), 'ymin': max(0,ymin),
                            'xmax': min(width,xmax), 'ymax': min(height,ymax)
                        })
                        self.statistics[normalized] += 1
                except (ValueError, AttributeError): 
                    continue

            return {'filename': filename, 'width': width, 'height': height, 'boxes': boxes}
        except (ET.ParseError, FileNotFoundError):
            return None

    def parse_dataset(self, ann_dir: str) -> List[Dict[str, Any]]:
        """Parses all XML files in the directory."""
        xml_files = list(Path(ann_dir).glob("*.xml"))
        print(f"Found {len(xml_files)} XML files")

        for f in tqdm(xml_files, desc="Parsing XML"):
            result = self.parse_xml(str(f))
            if result and result['boxes']:
                self.annotations.append(result)

        print(f"\\n✓ Parsed: {len(self.annotations)} images")
        total = sum(self.statistics.values())
        print("\\nClass Distribution:")
        for cls, cnt in sorted(self.statistics.items(), key=lambda x: -x[1]):
            percentage = (cnt/total*100) if total > 0 else 0
            print(f"  {cls}: {cnt:,} ({percentage:.1f}%)")

        return self.annotations
