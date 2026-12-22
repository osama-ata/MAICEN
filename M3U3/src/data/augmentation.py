
import albumentations as A

class AugmentationPipeline:
    """
    Construction-site augmentations using Albumentations.
    Simulates: lighting changes, dust, motion blur, different helmet colors.
    """
    def __init__(self):
        self.transform = A.Compose([
            A.RandomBrightnessContrast(brightness_limit=0.3, contrast_limit=0.3, p=0.5),
            A.GaussNoise(var_limit=(10, 50), p=0.3),
            A.MotionBlur(blur_limit=5, p=0.2),
            A.HorizontalFlip(p=0.5),
            A.Rotate(limit=15, p=0.3),
            A.HueSaturationValue(hue_shift_limit=20, sat_shift_limit=30, val_shift_limit=20, p=0.3),
        ], bbox_params=A.BboxParams(format='pascal_voc', label_fields=['labels']))

        print("\\n🔄 Augmentation Pipeline:")
        print("  • Brightness/Contrast (lighting)")
        print("  • Gaussian Noise (dust/grain)")
        print("  • Motion Blur (camera movement)")
        print("  • Horizontal Flip & Rotation")
        print("  • Hue/Saturation (helmet colors)")
        print("  Note: YOLO also applies mosaic/mixup during training")
