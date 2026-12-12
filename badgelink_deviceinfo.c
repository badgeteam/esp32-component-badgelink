
// SPDX-Copyright-Text: 2026 Nicolai Electronics
// SPDX-License-Identifier: MIT

#include "badgelink_deviceinfo.h"
#include "string.h"

// Handle a DeviceInfo request.
void badgelink_deviceinfo_handle(void) {
    if (!badgelink_has_device_info_callback()) {
        // No host registered a handler for device info (e.g. target doesn't
        // implement it yet).
        badgelink_status_unsupported();
        return;
    }

    badgelink_device_info_t info = {0};
    if (!badgelink_call_device_info(&info)) {
        badgelink_status_int_err();
        return;
    }

    badgelink_packet.which_packet                = badgelink_Packet_response_tag;
    badgelink_packet.packet.response.status_code = badgelink_StatusCode_StatusOk;
    badgelink_packet.packet.response.which_resp  = badgelink_Response_device_info_resp_tag;
    badgelink_DeviceInfoResp* resp               = &badgelink_packet.packet.response.resp.device_info_resp;
    memset(resp, 0, sizeof(*resp));

    strlcpy(resp->launcher_version, info.launcher_version, sizeof(resp->launcher_version));
    strlcpy(resp->radio_firmware_version, info.radio_firmware_version, sizeof(resp->radio_firmware_version));
    strlcpy(resp->coprocessor_firmware_version, info.coprocessor_firmware_version,
            sizeof(resp->coprocessor_firmware_version));
    strlcpy(resp->board_name, info.board_name, sizeof(resp->board_name));

    resp->has_identity = info.has_identity;
    if (info.has_identity) {
        badgelink_HardwareIdentity* identity = &resp->identity;
        strlcpy(identity->name, info.name, sizeof(identity->name));
        strlcpy(identity->vendor, info.vendor, sizeof(identity->vendor));
        identity->revision = info.revision;
        strlcpy(identity->color, info.color, sizeof(identity->color));
        strlcpy(identity->region, info.region, sizeof(identity->region));
        strlcpy(identity->lora_module, info.lora_module, sizeof(identity->lora_module));
        strlcpy(identity->lcd_type, info.lcd_type, sizeof(identity->lcd_type));
        identity->uid.size = sizeof(info.uid);
        memcpy(identity->uid.bytes, info.uid, sizeof(info.uid));
        identity->mac.size = sizeof(info.mac);
        memcpy(identity->mac.bytes, info.mac, sizeof(info.mac));
        identity->waver_rev_major = info.waver_rev_major;
        identity->waver_rev_minor = info.waver_rev_minor;
    }

    badgelink_send_packet();
}
