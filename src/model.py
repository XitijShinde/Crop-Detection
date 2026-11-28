"""Model definition and image transforms shared by training and inference."""
from __future__ import annotations

import torch
from torch import nn
from torchvision import models, transforms

IMAGE_SIZE = 224
RESIZE_SIZE = 256
IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def build_classifier(num_classes: int, pretrained: bool = True) -> nn.Module:
    """EfficientNet-B0 (ImageNet weights) with a new classification head."""
    weights = models.EfficientNet_B0_Weights.IMAGENET1K_V1 if pretrained else None
    net = models.efficientnet_b0(weights=weights)
    in_features = net.classifier[1].in_features
    net.classifier = nn.Sequential(nn.Dropout(p=0.3), nn.Linear(in_features, num_classes))
    return net


def build_domain_backbone(pretrained: bool = True) -> nn.Module:
    """Frozen ImageNet EfficientNet-B0 feature extractor (1280-d) used by the
    'is this similar to a PlantDoc leaf photograph?' gate. It is never fine-tuned,
    so its features stay general and unrelated scenes (lakes, roads, ...) remain far
    from leaf photographs in its feature space."""
    weights = models.EfficientNet_B0_Weights.IMAGENET1K_V1 if pretrained else None
    net = models.efficientnet_b0(weights=weights)
    net.classifier = nn.Identity()
    net.eval()
    for p in net.parameters():
        p.requires_grad_(False)
    return net


def classifier_features(net: nn.Module, x: torch.Tensor) -> torch.Tensor:
    return torch.flatten(net.avgpool(net.features(x)), 1)


def eval_transform(size: int = IMAGE_SIZE) -> transforms.Compose:
    return transforms.Compose([
        transforms.Resize(round(size * RESIZE_SIZE / IMAGE_SIZE)),
        transforms.CenterCrop(size),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])


def train_transform(size: int = IMAGE_SIZE) -> transforms.Compose:
    """Augmentations suited to natural field/internet photographs."""
    return transforms.Compose([
        transforms.RandomResizedCrop(size, scale=(0.45, 1.0), ratio=(0.75, 1.33)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(p=0.2),
        transforms.RandomApply([transforms.RandomRotation(20)], p=0.4),
        transforms.ColorJitter(brightness=0.25, contrast=0.25, saturation=0.2, hue=0.03),
        transforms.RandomApply([transforms.GaussianBlur(5, sigma=(0.1, 1.5))], p=0.15),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
        transforms.RandomErasing(p=0.2, scale=(0.02, 0.12)),
    ])


def get_device() -> torch.device:
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")
