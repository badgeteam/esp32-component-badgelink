// SPDX-Copyright-Text: 2026 Nicolai Electronics
// SPDX-License-Identifier: MIT

#include "badgelink_screenshot.h"
#include <inttypes.h>
#include <stdlib.h>
#include <string.h>
#include "esp_crc.h"
#include "esp_log.h"

static char const TAG[] = "badgelink_screenshot";

static badgelink_screenshot_t screenshot = {0};

static void screenshot_release(void) {
    free(screenshot.data);
    memset(&screenshot, 0, sizeof(screenshot));
}

// Handle a Screenshot request.
void badgelink_screenshot_handle(void) {
    if (!badgelink_has_screenshot_callback()) {
        badgelink_status_unsupported();
        return;
    }

    if (badgelink_xfer_type != BADGELINK_XFER_NONE) {
        badgelink_status_ill_state();
        return;
    }

    if (!badgelink_call_screenshot(&screenshot)) {
        ESP_LOGE(TAG, "Failed to capture screenshot");
        screenshot_release();
        badgelink_status_int_err();
        return;
    }

    if (screenshot.data == NULL || screenshot.size == 0) {
        ESP_LOGE(TAG, "Screenshot callback returned no image data");
        screenshot_release();
        badgelink_status_int_err();
        return;
    }

    badgelink_ImageFormat format;
    switch (screenshot.format) {
        case BADGELINK_IMAGE_FORMAT_PNG:
            format = badgelink_ImageFormat_ImageFormatPng;
            break;
        default:
            ESP_LOGE(TAG, "Unknown screenshot image format %d", (int)screenshot.format);
            screenshot_release();
            badgelink_status_int_err();
            return;
    }

    // Set up transfer.
    badgelink_xfer_type      = BADGELINK_XFER_SCREENSHOT;
    badgelink_xfer_is_upload = false;
    badgelink_xfer_pos       = 0;
    badgelink_xfer_size      = screenshot.size;

    // Format response.
    badgelink_packet.which_packet                = badgelink_Packet_response_tag;
    badgelink_packet.packet.response.status_code = badgelink_StatusCode_StatusOk;
    badgelink_packet.packet.response.which_resp  = badgelink_Response_screenshot_resp_tag;
    badgelink_ScreenshotResp* resp               = &badgelink_packet.packet.response.resp.screenshot_resp;
    resp->format                                 = format;
    resp->width                                  = screenshot.width;
    resp->height                                 = screenshot.height;
    resp->size                                   = screenshot.size;
    resp->crc32                                  = esp_crc32_le(0, screenshot.data, screenshot.size);

    ESP_LOGI(TAG, "Screenshot download started (%" PRIu32 "x%" PRIu32 ", %" PRIu32 " bytes)", resp->width, resp->height,
             resp->size);
    badgelink_send_packet();
}

// Handle a screenshot download (badge->host) transfer.
void badgelink_screenshot_xfer_download(void) {
    badgelink_packet.which_packet                = badgelink_Packet_response_tag;
    badgelink_packet.packet.response.status_code = badgelink_StatusCode_StatusOk;
    badgelink_packet.packet.response.which_resp  = badgelink_Response_download_chunk_tag;
    badgelink_Chunk* chunk                       = &badgelink_packet.packet.response.resp.download_chunk;

    size_t remaining = badgelink_xfer_size - badgelink_xfer_pos;
    size_t len       = remaining < sizeof(chunk->data.bytes) ? remaining : sizeof(chunk->data.bytes);

    chunk->position  = badgelink_xfer_pos;
    chunk->data.size = len;
    memcpy(chunk->data.bytes, screenshot.data + badgelink_xfer_pos, len);
    badgelink_send_packet();
}

// Finish a screenshot transfer.
void badgelink_screenshot_xfer_stop(bool abnormal) {
    screenshot_release();
    if (abnormal) {
        ESP_LOGE(TAG, "Screenshot download aborted");
    } else {
        ESP_LOGI(TAG, "Screenshot download finished");
        badgelink_status_ok();
    }
}
