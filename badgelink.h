
// SPDX-Copyright-Text: 2025 Julian Scheffers
// SPDX-License-Identifier: MIT

#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef void (*usb_callback_t)(uint8_t const* data, size_t len);

// Callback invoked just before badgelink causes the host device to reboot
// into a launched app. Host should put hardware (USB, radio, etc.) into a
// known state. If no callback is registered, no action is taken.
typedef void (*badgelink_prepare_device_cb_t)(void);

// USB mode requested by a connected badgelink host. Translates protobuf
// values into a host-agnostic enum so badgelink doesn't depend on
// launcher-side type definitions.
typedef enum {
    BADGELINK_USB_MODE_DEBUG  = 0,
    BADGELINK_USB_MODE_DEVICE = 1,
} badgelink_usb_mode_t;

// Callback invoked when a host requests a USB mode switch via the
// SetUsbMode request. If no callback is registered, the request is
// answered with StatusNotSupported.
typedef void (*badgelink_set_usb_mode_cb_t)(badgelink_usb_mode_t mode);

// Hardware identity and version information shown on the on-device "Device
// information" page. Plain C types (not the protobuf-generated ones) so the
// callback implementation doesn't need to depend on nanopb.
typedef struct {
    char launcher_version[32];
    char radio_firmware_version[32];
    char coprocessor_firmware_version[16];
    // Board/product type (bsp_device_get_name(), e.g. "Tanmatsu", "WHY2025",
    // "Konsool") - the authoritative device type, not dependent on efuse
    // provisioning like the hardware identity fields below are.
    char board_name[32];

    // False on targets without a hardware identity EEPROM (see
    // device_information.c's CONFIG_IDF_TARGET_ESP32P4 guard); the fields
    // below are left zeroed/empty in that case.
    bool     has_identity;
    char     name[17];
    char     vendor[24];
    uint32_t revision;
    char     color[24];
    char     region[3];
    char     lora_module[40];
    char     lcd_type[32];
    uint8_t  uid[16];
    uint8_t  mac[6];
    uint32_t waver_rev_major;
    uint32_t waver_rev_minor;
} badgelink_device_info_t;

// Callback invoked to gather device information for a DeviceInfo request.
// Return false to report the request as unsupported. If no callback is
// registered, the request is answered with StatusNotSupported.
typedef bool (*badgelink_device_info_cb_t)(badgelink_device_info_t* out);

// Encoding of the image produced by a screenshot callback.
typedef enum {
    BADGELINK_IMAGE_FORMAT_PNG = 0,
} badgelink_image_format_t;

// Encoded image of the screen contents, filled in by a screenshot callback.
typedef struct {
    badgelink_image_format_t format;
    uint32_t                 width;
    uint32_t                 height;
    // Encoded image data, allocated with malloc(). Badgelink takes ownership
    // and releases it with free() once the transfer to the host has ended.
    uint8_t*                 data;
    size_t                   size;
} badgelink_screenshot_t;

// Callback invoked to capture the screen contents for a Screenshot request.
// Return false if no image could be produced. If no callback is registered,
// the request is answered with StatusNotSupported.
typedef bool (*badgelink_screenshot_cb_t)(badgelink_screenshot_t* out);

// Kind of input event a connected badgelink host asks to inject.
typedef enum {
    BADGELINK_INPUT_EVENT_NAVIGATION = 0,
    BADGELINK_INPUT_EVENT_KEYBOARD   = 1,
    BADGELINK_INPUT_EVENT_ACTION     = 2,
    BADGELINK_INPUT_EVENT_SCANCODE   = 3,
} badgelink_input_event_type_t;

// Input event requested by a connected badgelink host. Navigation keys,
// action types, scancodes and modifier bits are numbered like their
// counterparts in the badge-bsp input API (bsp_input_navigation_key_t,
// bsp_input_action_type_t, bsp_input_scancode_t and BSP_INPUT_MODIFIER_*).
typedef struct {
    badgelink_input_event_type_t type;
    union {
        struct {
            uint32_t key;
            uint32_t modifiers;
            bool     state;
        } navigation;
        struct {
            char     utf8[7];
            uint32_t modifiers;
        } keyboard;
        struct {
            uint32_t type;
            bool     state;
        } action;
        struct {
            uint32_t scancode;
            bool     state;
        } scancode;
    };
} badgelink_input_event_t;

// Callback invoked to inject an input event for an InputEvent request.
// Return false if the event could not be delivered. If no callback is
// registered, the request is answered with StatusNotSupported.
typedef bool (*badgelink_input_event_cb_t)(badgelink_input_event_t const* event);

// Register the prepare-device-for-app-launch callback. Pass NULL to clear.
void badgelink_set_prepare_device_callback(badgelink_prepare_device_cb_t cb);

// Register the set-USB-mode callback. Pass NULL to clear.
void badgelink_set_usb_mode_callback(badgelink_set_usb_mode_cb_t cb);

// Register the device-information callback. Pass NULL to clear.
void badgelink_set_device_info_callback(badgelink_device_info_cb_t cb);

// Register the screenshot callback. Pass NULL to clear.
void badgelink_set_screenshot_callback(badgelink_screenshot_cb_t cb);

// Register the input event callback. Pass NULL to clear.
void badgelink_set_input_event_callback(badgelink_input_event_cb_t cb);

// Prepare the data for the BadgeLink service to start.
void badgelink_init();

// Start the badgelink service.
void badgelink_start(usb_callback_t usb_callback);

// Handle received data.
void badgelink_rxdata_cb(uint8_t const* data, size_t len);

// Get the negotiated protocol version.
uint16_t badgelink_get_protocol_version();
