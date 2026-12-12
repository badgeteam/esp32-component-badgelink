// SPDX-Copyright-Text: 2026 Nicolai Electronics
// SPDX-License-Identifier: MIT

#pragma once

#include "badgelink_internal.h"

// Handle a Screenshot request.
void badgelink_screenshot_handle(void);
// Handle a screenshot download (badge->host) transfer.
void badgelink_screenshot_xfer_download(void);
// Finish a screenshot transfer.
void badgelink_screenshot_xfer_stop(bool abnormal);
