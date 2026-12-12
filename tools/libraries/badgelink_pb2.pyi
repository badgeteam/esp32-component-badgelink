from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class FsActionType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    FsActionList: _ClassVar[FsActionType]
    FsActionDelete: _ClassVar[FsActionType]
    FsActionMkdir: _ClassVar[FsActionType]
    FsActionUpload: _ClassVar[FsActionType]
    FsActionDownload: _ClassVar[FsActionType]
    FsActionStat: _ClassVar[FsActionType]
    FsActionCrc23: _ClassVar[FsActionType]
    FsActionGetUsage: _ClassVar[FsActionType]
    FsActionRmdir: _ClassVar[FsActionType]
    FsActionCopy: _ClassVar[FsActionType]
    FsActionRename: _ClassVar[FsActionType]
    FsActionListFilesystems: _ClassVar[FsActionType]

class NvsActionType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    NvsActionList: _ClassVar[NvsActionType]
    NvsActionRead: _ClassVar[NvsActionType]
    NvsActionWrite: _ClassVar[NvsActionType]
    NvsActionDelete: _ClassVar[NvsActionType]

class NvsValueType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    NvsValueUint8: _ClassVar[NvsValueType]
    NvsValueInt8: _ClassVar[NvsValueType]
    NvsValueUint16: _ClassVar[NvsValueType]
    NvsValueInt16: _ClassVar[NvsValueType]
    NvsValueUint32: _ClassVar[NvsValueType]
    NvsValueInt32: _ClassVar[NvsValueType]
    NvsValueUint64: _ClassVar[NvsValueType]
    NvsValueInt64: _ClassVar[NvsValueType]
    NvsValueString: _ClassVar[NvsValueType]
    NvsValueBlob: _ClassVar[NvsValueType]

class StatusCode(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    StatusOk: _ClassVar[StatusCode]
    StatusNotSupported: _ClassVar[StatusCode]
    StatusNotFound: _ClassVar[StatusCode]
    StatusMalformed: _ClassVar[StatusCode]
    StatusInternalError: _ClassVar[StatusCode]
    StatusIllegalState: _ClassVar[StatusCode]
    StatusNoSpace: _ClassVar[StatusCode]
    StatusNotEmpty: _ClassVar[StatusCode]
    StatusIsFile: _ClassVar[StatusCode]
    StatusIsDir: _ClassVar[StatusCode]
    StatusExists: _ClassVar[StatusCode]

class UsbMode(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    UsbModeDebug: _ClassVar[UsbMode]
    UsbModeDevice: _ClassVar[UsbMode]

class XferReq(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    XferContinue: _ClassVar[XferReq]
    XferAbort: _ClassVar[XferReq]
    XferFinish: _ClassVar[XferReq]

class ImageFormat(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    ImageFormatPng: _ClassVar[ImageFormat]

class NavigationKey(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    NavKeyNone: _ClassVar[NavigationKey]
    NavKeyEsc: _ClassVar[NavigationKey]
    NavKeyLeft: _ClassVar[NavigationKey]
    NavKeyRight: _ClassVar[NavigationKey]
    NavKeyUp: _ClassVar[NavigationKey]
    NavKeyDown: _ClassVar[NavigationKey]
    NavKeyHome: _ClassVar[NavigationKey]
    NavKeyEnd: _ClassVar[NavigationKey]
    NavKeyPageUp: _ClassVar[NavigationKey]
    NavKeyPageDown: _ClassVar[NavigationKey]
    NavKeyMenu: _ClassVar[NavigationKey]
    NavKeyStart: _ClassVar[NavigationKey]
    NavKeySelect: _ClassVar[NavigationKey]
    NavKeyReturn: _ClassVar[NavigationKey]
    NavKeySuper: _ClassVar[NavigationKey]
    NavKeyTab: _ClassVar[NavigationKey]
    NavKeyBackspace: _ClassVar[NavigationKey]
    NavKeySpaceLeft: _ClassVar[NavigationKey]
    NavKeySpaceMiddle: _ClassVar[NavigationKey]
    NavKeySpaceRight: _ClassVar[NavigationKey]
    NavKeyF1: _ClassVar[NavigationKey]
    NavKeyF2: _ClassVar[NavigationKey]
    NavKeyF3: _ClassVar[NavigationKey]
    NavKeyF4: _ClassVar[NavigationKey]
    NavKeyF5: _ClassVar[NavigationKey]
    NavKeyF6: _ClassVar[NavigationKey]
    NavKeyF7: _ClassVar[NavigationKey]
    NavKeyF8: _ClassVar[NavigationKey]
    NavKeyF9: _ClassVar[NavigationKey]
    NavKeyF10: _ClassVar[NavigationKey]
    NavKeyF11: _ClassVar[NavigationKey]
    NavKeyF12: _ClassVar[NavigationKey]
    NavKeyGamepadA: _ClassVar[NavigationKey]
    NavKeyGamepadB: _ClassVar[NavigationKey]
    NavKeyGamepadX: _ClassVar[NavigationKey]
    NavKeyGamepadY: _ClassVar[NavigationKey]
    NavKeyJoystickPress: _ClassVar[NavigationKey]
    NavKeyVolumeUp: _ClassVar[NavigationKey]
    NavKeyVolumeDown: _ClassVar[NavigationKey]

class InputAction(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    InputActionNone: _ClassVar[InputAction]
    InputActionSdCard: _ClassVar[InputAction]
    InputActionAudioJack: _ClassVar[InputAction]
    InputActionPowerButton: _ClassVar[InputAction]
    InputActionFpgaCdone: _ClassVar[InputAction]
    InputActionPmicFault: _ClassVar[InputAction]
FsActionList: FsActionType
FsActionDelete: FsActionType
FsActionMkdir: FsActionType
FsActionUpload: FsActionType
FsActionDownload: FsActionType
FsActionStat: FsActionType
FsActionCrc23: FsActionType
FsActionGetUsage: FsActionType
FsActionRmdir: FsActionType
FsActionCopy: FsActionType
FsActionRename: FsActionType
FsActionListFilesystems: FsActionType
NvsActionList: NvsActionType
NvsActionRead: NvsActionType
NvsActionWrite: NvsActionType
NvsActionDelete: NvsActionType
NvsValueUint8: NvsValueType
NvsValueInt8: NvsValueType
NvsValueUint16: NvsValueType
NvsValueInt16: NvsValueType
NvsValueUint32: NvsValueType
NvsValueInt32: NvsValueType
NvsValueUint64: NvsValueType
NvsValueInt64: NvsValueType
NvsValueString: NvsValueType
NvsValueBlob: NvsValueType
StatusOk: StatusCode
StatusNotSupported: StatusCode
StatusNotFound: StatusCode
StatusMalformed: StatusCode
StatusInternalError: StatusCode
StatusIllegalState: StatusCode
StatusNoSpace: StatusCode
StatusNotEmpty: StatusCode
StatusIsFile: StatusCode
StatusIsDir: StatusCode
StatusExists: StatusCode
UsbModeDebug: UsbMode
UsbModeDevice: UsbMode
XferContinue: XferReq
XferAbort: XferReq
XferFinish: XferReq
ImageFormatPng: ImageFormat
NavKeyNone: NavigationKey
NavKeyEsc: NavigationKey
NavKeyLeft: NavigationKey
NavKeyRight: NavigationKey
NavKeyUp: NavigationKey
NavKeyDown: NavigationKey
NavKeyHome: NavigationKey
NavKeyEnd: NavigationKey
NavKeyPageUp: NavigationKey
NavKeyPageDown: NavigationKey
NavKeyMenu: NavigationKey
NavKeyStart: NavigationKey
NavKeySelect: NavigationKey
NavKeyReturn: NavigationKey
NavKeySuper: NavigationKey
NavKeyTab: NavigationKey
NavKeyBackspace: NavigationKey
NavKeySpaceLeft: NavigationKey
NavKeySpaceMiddle: NavigationKey
NavKeySpaceRight: NavigationKey
NavKeyF1: NavigationKey
NavKeyF2: NavigationKey
NavKeyF3: NavigationKey
NavKeyF4: NavigationKey
NavKeyF5: NavigationKey
NavKeyF6: NavigationKey
NavKeyF7: NavigationKey
NavKeyF8: NavigationKey
NavKeyF9: NavigationKey
NavKeyF10: NavigationKey
NavKeyF11: NavigationKey
NavKeyF12: NavigationKey
NavKeyGamepadA: NavigationKey
NavKeyGamepadB: NavigationKey
NavKeyGamepadX: NavigationKey
NavKeyGamepadY: NavigationKey
NavKeyJoystickPress: NavigationKey
NavKeyVolumeUp: NavigationKey
NavKeyVolumeDown: NavigationKey
InputActionNone: InputAction
InputActionSdCard: InputAction
InputActionAudioJack: InputAction
InputActionPowerButton: InputAction
InputActionFpgaCdone: InputAction
InputActionPmicFault: InputAction

class AppfsActionReq(_message.Message):
    __slots__ = ("metadata", "slug", "type", "crc32", "list_offset")
    METADATA_FIELD_NUMBER: _ClassVar[int]
    SLUG_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    CRC32_FIELD_NUMBER: _ClassVar[int]
    LIST_OFFSET_FIELD_NUMBER: _ClassVar[int]
    metadata: AppfsMetadata
    slug: str
    type: FsActionType
    crc32: int
    list_offset: int
    def __init__(self, metadata: _Optional[_Union[AppfsMetadata, _Mapping]] = ..., slug: _Optional[str] = ..., type: _Optional[_Union[FsActionType, str]] = ..., crc32: _Optional[int] = ..., list_offset: _Optional[int] = ...) -> None: ...

class AppfsActionResp(_message.Message):
    __slots__ = ("metadata", "crc32", "list", "usage", "size")
    METADATA_FIELD_NUMBER: _ClassVar[int]
    CRC32_FIELD_NUMBER: _ClassVar[int]
    LIST_FIELD_NUMBER: _ClassVar[int]
    USAGE_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    metadata: AppfsMetadata
    crc32: int
    list: AppfsList
    usage: FsUsage
    size: int
    def __init__(self, metadata: _Optional[_Union[AppfsMetadata, _Mapping]] = ..., crc32: _Optional[int] = ..., list: _Optional[_Union[AppfsList, _Mapping]] = ..., usage: _Optional[_Union[FsUsage, _Mapping]] = ..., size: _Optional[int] = ...) -> None: ...

class AppfsList(_message.Message):
    __slots__ = ("list", "total_size")
    LIST_FIELD_NUMBER: _ClassVar[int]
    TOTAL_SIZE_FIELD_NUMBER: _ClassVar[int]
    list: _containers.RepeatedCompositeFieldContainer[AppfsMetadata]
    total_size: int
    def __init__(self, list: _Optional[_Iterable[_Union[AppfsMetadata, _Mapping]]] = ..., total_size: _Optional[int] = ...) -> None: ...

class AppfsMetadata(_message.Message):
    __slots__ = ("slug", "title", "version", "size")
    SLUG_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    VERSION_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    slug: str
    title: str
    version: int
    size: int
    def __init__(self, slug: _Optional[str] = ..., title: _Optional[str] = ..., version: _Optional[int] = ..., size: _Optional[int] = ...) -> None: ...

class Chunk(_message.Message):
    __slots__ = ("position", "data")
    POSITION_FIELD_NUMBER: _ClassVar[int]
    DATA_FIELD_NUMBER: _ClassVar[int]
    position: int
    data: bytes
    def __init__(self, position: _Optional[int] = ..., data: _Optional[bytes] = ...) -> None: ...

class FsActionReq(_message.Message):
    __slots__ = ("type", "path", "crc32", "list_offset", "size", "dest_path")
    TYPE_FIELD_NUMBER: _ClassVar[int]
    PATH_FIELD_NUMBER: _ClassVar[int]
    CRC32_FIELD_NUMBER: _ClassVar[int]
    LIST_OFFSET_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    DEST_PATH_FIELD_NUMBER: _ClassVar[int]
    type: FsActionType
    path: str
    crc32: int
    list_offset: int
    size: int
    dest_path: str
    def __init__(self, type: _Optional[_Union[FsActionType, str]] = ..., path: _Optional[str] = ..., crc32: _Optional[int] = ..., list_offset: _Optional[int] = ..., size: _Optional[int] = ..., dest_path: _Optional[str] = ...) -> None: ...

class FsActionResp(_message.Message):
    __slots__ = ("stat", "crc32", "list", "usage", "filesystems", "size")
    STAT_FIELD_NUMBER: _ClassVar[int]
    CRC32_FIELD_NUMBER: _ClassVar[int]
    LIST_FIELD_NUMBER: _ClassVar[int]
    USAGE_FIELD_NUMBER: _ClassVar[int]
    FILESYSTEMS_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    stat: FsStat
    crc32: int
    list: FsDirentList
    usage: FsUsage
    filesystems: FsFilesystemList
    size: int
    def __init__(self, stat: _Optional[_Union[FsStat, _Mapping]] = ..., crc32: _Optional[int] = ..., list: _Optional[_Union[FsDirentList, _Mapping]] = ..., usage: _Optional[_Union[FsUsage, _Mapping]] = ..., filesystems: _Optional[_Union[FsFilesystemList, _Mapping]] = ..., size: _Optional[int] = ...) -> None: ...

class FsFilesystemEntry(_message.Message):
    __slots__ = ("name", "size", "used")
    NAME_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    USED_FIELD_NUMBER: _ClassVar[int]
    name: str
    size: int
    used: int
    def __init__(self, name: _Optional[str] = ..., size: _Optional[int] = ..., used: _Optional[int] = ...) -> None: ...

class FsFilesystemList(_message.Message):
    __slots__ = ("filesystems",)
    FILESYSTEMS_FIELD_NUMBER: _ClassVar[int]
    filesystems: _containers.RepeatedCompositeFieldContainer[FsFilesystemEntry]
    def __init__(self, filesystems: _Optional[_Iterable[_Union[FsFilesystemEntry, _Mapping]]] = ...) -> None: ...

class FsDirent(_message.Message):
    __slots__ = ("name", "is_dir")
    NAME_FIELD_NUMBER: _ClassVar[int]
    IS_DIR_FIELD_NUMBER: _ClassVar[int]
    name: str
    is_dir: bool
    def __init__(self, name: _Optional[str] = ..., is_dir: _Optional[bool] = ...) -> None: ...

class FsDirentList(_message.Message):
    __slots__ = ("list", "total_size")
    LIST_FIELD_NUMBER: _ClassVar[int]
    TOTAL_SIZE_FIELD_NUMBER: _ClassVar[int]
    list: _containers.RepeatedCompositeFieldContainer[FsDirent]
    total_size: int
    def __init__(self, list: _Optional[_Iterable[_Union[FsDirent, _Mapping]]] = ..., total_size: _Optional[int] = ...) -> None: ...

class FsStat(_message.Message):
    __slots__ = ("size", "mtime", "ctime", "atime", "is_dir")
    SIZE_FIELD_NUMBER: _ClassVar[int]
    MTIME_FIELD_NUMBER: _ClassVar[int]
    CTIME_FIELD_NUMBER: _ClassVar[int]
    ATIME_FIELD_NUMBER: _ClassVar[int]
    IS_DIR_FIELD_NUMBER: _ClassVar[int]
    size: int
    mtime: int
    ctime: int
    atime: int
    is_dir: bool
    def __init__(self, size: _Optional[int] = ..., mtime: _Optional[int] = ..., ctime: _Optional[int] = ..., atime: _Optional[int] = ..., is_dir: _Optional[bool] = ...) -> None: ...

class FsUsage(_message.Message):
    __slots__ = ("size", "used")
    SIZE_FIELD_NUMBER: _ClassVar[int]
    USED_FIELD_NUMBER: _ClassVar[int]
    size: int
    used: int
    def __init__(self, size: _Optional[int] = ..., used: _Optional[int] = ...) -> None: ...

class NvsActionReq(_message.Message):
    __slots__ = ("type", "namespc", "key", "wdata", "list_offset", "read_type")
    TYPE_FIELD_NUMBER: _ClassVar[int]
    NAMESPC_FIELD_NUMBER: _ClassVar[int]
    KEY_FIELD_NUMBER: _ClassVar[int]
    WDATA_FIELD_NUMBER: _ClassVar[int]
    LIST_OFFSET_FIELD_NUMBER: _ClassVar[int]
    READ_TYPE_FIELD_NUMBER: _ClassVar[int]
    type: NvsActionType
    namespc: str
    key: str
    wdata: NvsValue
    list_offset: int
    read_type: NvsValueType
    def __init__(self, type: _Optional[_Union[NvsActionType, str]] = ..., namespc: _Optional[str] = ..., key: _Optional[str] = ..., wdata: _Optional[_Union[NvsValue, _Mapping]] = ..., list_offset: _Optional[int] = ..., read_type: _Optional[_Union[NvsValueType, str]] = ...) -> None: ...

class NvsActionResp(_message.Message):
    __slots__ = ("rdata", "entries")
    RDATA_FIELD_NUMBER: _ClassVar[int]
    ENTRIES_FIELD_NUMBER: _ClassVar[int]
    rdata: NvsValue
    entries: NvsEntriesList
    def __init__(self, rdata: _Optional[_Union[NvsValue, _Mapping]] = ..., entries: _Optional[_Union[NvsEntriesList, _Mapping]] = ...) -> None: ...

class NvsEntriesList(_message.Message):
    __slots__ = ("entries", "total_entries")
    ENTRIES_FIELD_NUMBER: _ClassVar[int]
    TOTAL_ENTRIES_FIELD_NUMBER: _ClassVar[int]
    entries: _containers.RepeatedCompositeFieldContainer[NvsEntry]
    total_entries: int
    def __init__(self, entries: _Optional[_Iterable[_Union[NvsEntry, _Mapping]]] = ..., total_entries: _Optional[int] = ...) -> None: ...

class NvsEntry(_message.Message):
    __slots__ = ("type", "namespc", "key")
    TYPE_FIELD_NUMBER: _ClassVar[int]
    NAMESPC_FIELD_NUMBER: _ClassVar[int]
    KEY_FIELD_NUMBER: _ClassVar[int]
    type: NvsValueType
    namespc: str
    key: str
    def __init__(self, type: _Optional[_Union[NvsValueType, str]] = ..., namespc: _Optional[str] = ..., key: _Optional[str] = ...) -> None: ...

class NvsValue(_message.Message):
    __slots__ = ("numericval", "stringval", "blobval", "type")
    NUMERICVAL_FIELD_NUMBER: _ClassVar[int]
    STRINGVAL_FIELD_NUMBER: _ClassVar[int]
    BLOBVAL_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    numericval: int
    stringval: str
    blobval: bytes
    type: NvsValueType
    def __init__(self, numericval: _Optional[int] = ..., stringval: _Optional[str] = ..., blobval: _Optional[bytes] = ..., type: _Optional[_Union[NvsValueType, str]] = ...) -> None: ...

class Packet(_message.Message):
    __slots__ = ("request", "response", "sync", "serial")
    REQUEST_FIELD_NUMBER: _ClassVar[int]
    RESPONSE_FIELD_NUMBER: _ClassVar[int]
    SYNC_FIELD_NUMBER: _ClassVar[int]
    SERIAL_FIELD_NUMBER: _ClassVar[int]
    request: Request
    response: Response
    sync: bool
    serial: int
    def __init__(self, request: _Optional[_Union[Request, _Mapping]] = ..., response: _Optional[_Union[Response, _Mapping]] = ..., sync: _Optional[bool] = ..., serial: _Optional[int] = ...) -> None: ...

class Request(_message.Message):
    __slots__ = ("upload_chunk", "appfs_action", "fs_action", "nvs_action", "start_app", "xfer_ctrl", "version_req", "set_usb_mode", "device_info", "screenshot", "input_event")
    UPLOAD_CHUNK_FIELD_NUMBER: _ClassVar[int]
    APPFS_ACTION_FIELD_NUMBER: _ClassVar[int]
    FS_ACTION_FIELD_NUMBER: _ClassVar[int]
    NVS_ACTION_FIELD_NUMBER: _ClassVar[int]
    START_APP_FIELD_NUMBER: _ClassVar[int]
    XFER_CTRL_FIELD_NUMBER: _ClassVar[int]
    VERSION_REQ_FIELD_NUMBER: _ClassVar[int]
    SET_USB_MODE_FIELD_NUMBER: _ClassVar[int]
    DEVICE_INFO_FIELD_NUMBER: _ClassVar[int]
    SCREENSHOT_FIELD_NUMBER: _ClassVar[int]
    INPUT_EVENT_FIELD_NUMBER: _ClassVar[int]
    upload_chunk: Chunk
    appfs_action: AppfsActionReq
    fs_action: FsActionReq
    nvs_action: NvsActionReq
    start_app: StartAppReq
    xfer_ctrl: XferReq
    version_req: VersionReq
    set_usb_mode: SetUsbModeReq
    device_info: DeviceInfoReq
    screenshot: ScreenshotReq
    input_event: InputEventReq
    def __init__(self, upload_chunk: _Optional[_Union[Chunk, _Mapping]] = ..., appfs_action: _Optional[_Union[AppfsActionReq, _Mapping]] = ..., fs_action: _Optional[_Union[FsActionReq, _Mapping]] = ..., nvs_action: _Optional[_Union[NvsActionReq, _Mapping]] = ..., start_app: _Optional[_Union[StartAppReq, _Mapping]] = ..., xfer_ctrl: _Optional[_Union[XferReq, str]] = ..., version_req: _Optional[_Union[VersionReq, _Mapping]] = ..., set_usb_mode: _Optional[_Union[SetUsbModeReq, _Mapping]] = ..., device_info: _Optional[_Union[DeviceInfoReq, _Mapping]] = ..., screenshot: _Optional[_Union[ScreenshotReq, _Mapping]] = ..., input_event: _Optional[_Union[InputEventReq, _Mapping]] = ...) -> None: ...

class Response(_message.Message):
    __slots__ = ("download_chunk", "appfs_resp", "fs_resp", "nvs_resp", "version_resp", "device_info_resp", "screenshot_resp", "status_code")
    DOWNLOAD_CHUNK_FIELD_NUMBER: _ClassVar[int]
    APPFS_RESP_FIELD_NUMBER: _ClassVar[int]
    FS_RESP_FIELD_NUMBER: _ClassVar[int]
    NVS_RESP_FIELD_NUMBER: _ClassVar[int]
    VERSION_RESP_FIELD_NUMBER: _ClassVar[int]
    DEVICE_INFO_RESP_FIELD_NUMBER: _ClassVar[int]
    SCREENSHOT_RESP_FIELD_NUMBER: _ClassVar[int]
    STATUS_CODE_FIELD_NUMBER: _ClassVar[int]
    download_chunk: Chunk
    appfs_resp: AppfsActionResp
    fs_resp: FsActionResp
    nvs_resp: NvsActionResp
    version_resp: VersionResp
    device_info_resp: DeviceInfoResp
    screenshot_resp: ScreenshotResp
    status_code: StatusCode
    def __init__(self, download_chunk: _Optional[_Union[Chunk, _Mapping]] = ..., appfs_resp: _Optional[_Union[AppfsActionResp, _Mapping]] = ..., fs_resp: _Optional[_Union[FsActionResp, _Mapping]] = ..., nvs_resp: _Optional[_Union[NvsActionResp, _Mapping]] = ..., version_resp: _Optional[_Union[VersionResp, _Mapping]] = ..., device_info_resp: _Optional[_Union[DeviceInfoResp, _Mapping]] = ..., screenshot_resp: _Optional[_Union[ScreenshotResp, _Mapping]] = ..., status_code: _Optional[_Union[StatusCode, str]] = ...) -> None: ...

class StartAppReq(_message.Message):
    __slots__ = ("slug", "arg")
    SLUG_FIELD_NUMBER: _ClassVar[int]
    ARG_FIELD_NUMBER: _ClassVar[int]
    slug: str
    arg: str
    def __init__(self, slug: _Optional[str] = ..., arg: _Optional[str] = ...) -> None: ...

class SetUsbModeReq(_message.Message):
    __slots__ = ("mode",)
    MODE_FIELD_NUMBER: _ClassVar[int]
    mode: UsbMode
    def __init__(self, mode: _Optional[_Union[UsbMode, str]] = ...) -> None: ...

class VersionReq(_message.Message):
    __slots__ = ("client_version",)
    CLIENT_VERSION_FIELD_NUMBER: _ClassVar[int]
    client_version: int
    def __init__(self, client_version: _Optional[int] = ...) -> None: ...

class VersionResp(_message.Message):
    __slots__ = ("server_version", "negotiated_version")
    SERVER_VERSION_FIELD_NUMBER: _ClassVar[int]
    NEGOTIATED_VERSION_FIELD_NUMBER: _ClassVar[int]
    server_version: int
    negotiated_version: int
    def __init__(self, server_version: _Optional[int] = ..., negotiated_version: _Optional[int] = ...) -> None: ...

class DeviceInfoReq(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class DeviceInfoResp(_message.Message):
    __slots__ = ("launcher_version", "radio_firmware_version", "coprocessor_firmware_version", "identity", "board_name")
    LAUNCHER_VERSION_FIELD_NUMBER: _ClassVar[int]
    RADIO_FIRMWARE_VERSION_FIELD_NUMBER: _ClassVar[int]
    COPROCESSOR_FIRMWARE_VERSION_FIELD_NUMBER: _ClassVar[int]
    IDENTITY_FIELD_NUMBER: _ClassVar[int]
    BOARD_NAME_FIELD_NUMBER: _ClassVar[int]
    launcher_version: str
    radio_firmware_version: str
    coprocessor_firmware_version: str
    identity: HardwareIdentity
    board_name: str
    def __init__(self, launcher_version: _Optional[str] = ..., radio_firmware_version: _Optional[str] = ..., coprocessor_firmware_version: _Optional[str] = ..., identity: _Optional[_Union[HardwareIdentity, _Mapping]] = ..., board_name: _Optional[str] = ...) -> None: ...

class HardwareIdentity(_message.Message):
    __slots__ = ("name", "vendor", "revision", "color", "region", "lora_module", "lcd_type", "uid", "mac", "waver_rev_major", "waver_rev_minor")
    NAME_FIELD_NUMBER: _ClassVar[int]
    VENDOR_FIELD_NUMBER: _ClassVar[int]
    REVISION_FIELD_NUMBER: _ClassVar[int]
    COLOR_FIELD_NUMBER: _ClassVar[int]
    REGION_FIELD_NUMBER: _ClassVar[int]
    LORA_MODULE_FIELD_NUMBER: _ClassVar[int]
    LCD_TYPE_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    MAC_FIELD_NUMBER: _ClassVar[int]
    WAVER_REV_MAJOR_FIELD_NUMBER: _ClassVar[int]
    WAVER_REV_MINOR_FIELD_NUMBER: _ClassVar[int]
    name: str
    vendor: str
    revision: int
    color: str
    region: str
    lora_module: str
    lcd_type: str
    uid: bytes
    mac: bytes
    waver_rev_major: int
    waver_rev_minor: int
    def __init__(self, name: _Optional[str] = ..., vendor: _Optional[str] = ..., revision: _Optional[int] = ..., color: _Optional[str] = ..., region: _Optional[str] = ..., lora_module: _Optional[str] = ..., lcd_type: _Optional[str] = ..., uid: _Optional[bytes] = ..., mac: _Optional[bytes] = ..., waver_rev_major: _Optional[int] = ..., waver_rev_minor: _Optional[int] = ...) -> None: ...

class ScreenshotReq(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class ScreenshotResp(_message.Message):
    __slots__ = ("format", "width", "height", "size", "crc32")
    FORMAT_FIELD_NUMBER: _ClassVar[int]
    WIDTH_FIELD_NUMBER: _ClassVar[int]
    HEIGHT_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    CRC32_FIELD_NUMBER: _ClassVar[int]
    format: ImageFormat
    width: int
    height: int
    size: int
    crc32: int
    def __init__(self, format: _Optional[_Union[ImageFormat, str]] = ..., width: _Optional[int] = ..., height: _Optional[int] = ..., size: _Optional[int] = ..., crc32: _Optional[int] = ...) -> None: ...

class NavigationEvent(_message.Message):
    __slots__ = ("key", "modifiers", "state")
    KEY_FIELD_NUMBER: _ClassVar[int]
    MODIFIERS_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    key: NavigationKey
    modifiers: int
    state: bool
    def __init__(self, key: _Optional[_Union[NavigationKey, str]] = ..., modifiers: _Optional[int] = ..., state: _Optional[bool] = ...) -> None: ...

class KeyboardEvent(_message.Message):
    __slots__ = ("utf8", "modifiers")
    UTF8_FIELD_NUMBER: _ClassVar[int]
    MODIFIERS_FIELD_NUMBER: _ClassVar[int]
    utf8: str
    modifiers: int
    def __init__(self, utf8: _Optional[str] = ..., modifiers: _Optional[int] = ...) -> None: ...

class ActionEvent(_message.Message):
    __slots__ = ("type", "state")
    TYPE_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    type: InputAction
    state: bool
    def __init__(self, type: _Optional[_Union[InputAction, str]] = ..., state: _Optional[bool] = ...) -> None: ...

class ScancodeEvent(_message.Message):
    __slots__ = ("scancode", "state")
    SCANCODE_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    scancode: int
    state: bool
    def __init__(self, scancode: _Optional[int] = ..., state: _Optional[bool] = ...) -> None: ...

class InputEventReq(_message.Message):
    __slots__ = ("navigation", "keyboard", "action", "scancode")
    NAVIGATION_FIELD_NUMBER: _ClassVar[int]
    KEYBOARD_FIELD_NUMBER: _ClassVar[int]
    ACTION_FIELD_NUMBER: _ClassVar[int]
    SCANCODE_FIELD_NUMBER: _ClassVar[int]
    navigation: NavigationEvent
    keyboard: KeyboardEvent
    action: ActionEvent
    scancode: ScancodeEvent
    def __init__(self, navigation: _Optional[_Union[NavigationEvent, _Mapping]] = ..., keyboard: _Optional[_Union[KeyboardEvent, _Mapping]] = ..., action: _Optional[_Union[ActionEvent, _Mapping]] = ..., scancode: _Optional[_Union[ScancodeEvent, _Mapping]] = ...) -> None: ...
