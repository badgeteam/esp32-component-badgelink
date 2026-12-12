// SPDX-Copyright-Text: 2026 Nicolai Electronics
// SPDX-License-Identifier: MIT

#include "badgelink_input.h"
#include <string.h>
#include "esp_log.h"

static char const TAG[] = "badgelink_input";

// Handle an InputEvent request.
void badgelink_input_handle(void) {
    badgelink_InputEventReq* req = &badgelink_packet.packet.request.req.input_event;

    badgelink_input_event_t event = {0};
    switch (req->which_event) {
        case badgelink_InputEventReq_navigation_tag:
            event.type                 = BADGELINK_INPUT_EVENT_NAVIGATION;
            event.navigation.key       = req->event.navigation.key;
            event.navigation.modifiers = req->event.navigation.modifiers;
            event.navigation.state     = req->event.navigation.state;
            break;
        case badgelink_InputEventReq_keyboard_tag:
            if (req->event.keyboard.utf8[0] == '\0') {
                badgelink_status_malformed();
                return;
            }
            event.type = BADGELINK_INPUT_EVENT_KEYBOARD;
            strlcpy(event.keyboard.utf8, req->event.keyboard.utf8, sizeof(event.keyboard.utf8));
            event.keyboard.modifiers = req->event.keyboard.modifiers;
            break;
        case badgelink_InputEventReq_action_tag:
            event.type         = BADGELINK_INPUT_EVENT_ACTION;
            event.action.type  = req->event.action.type;
            event.action.state = req->event.action.state;
            break;
        case badgelink_InputEventReq_scancode_tag:
            event.type              = BADGELINK_INPUT_EVENT_SCANCODE;
            event.scancode.scancode = req->event.scancode.scancode;
            event.scancode.state    = req->event.scancode.state;
            break;
        default:
            badgelink_status_malformed();
            return;
    }

    if (!badgelink_has_input_event_callback()) {
        badgelink_status_unsupported();
        return;
    }

    if (!badgelink_call_input_event(&event)) {
        ESP_LOGE(TAG, "Failed to inject input event");
        badgelink_status_int_err();
        return;
    }

    badgelink_status_ok();
}
