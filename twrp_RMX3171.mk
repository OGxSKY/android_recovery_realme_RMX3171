#
# Copyright (C) 2020-2024 The Android Open Source Project
# Copyright (C) 2020-2024 The TWRP Open Source Project
#
# SPDX-License-Identifier: Apache-2.0
#

# Inherit from those products. Most specific first.
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/base.mk)

# Inherit common TWRP product configuration
$(call inherit-product-if-exists, vendor/twrp/config/common.mk)

# Device identifiers
PRODUCT_DEVICE := RMX3171
PRODUCT_NAME := twrp_RMX3171
PRODUCT_BRAND := realme
PRODUCT_MODEL := realme narzo 30A
PRODUCT_MANUFACTURER := realme

# Dynamic partitions & fastbootd
PRODUCT_USE_DYNAMIC_PARTITIONS := true

PRODUCT_PACKAGES += \
    android.hardware.fastboot@1.0-impl-mock
