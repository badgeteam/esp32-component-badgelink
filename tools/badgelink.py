#!/usr/bin/env python3

# System libraries
import struct
import time
import os
import re
import sys
import random
import socket
from serial import Serial, SerialException
from cobs import cobs
from zlib import crc32
from usb import USBError
from argparse import ArgumentParser, ArgumentTypeError
from datetime import datetime
from typing import BinaryIO

# Custom libraries
from libraries.badgelink_pb2 import *
from libraries.device import BadgeUSB


nvs_untypes = {
    NvsValueUint8: 'u8',
    NvsValueInt8: 'i8',
    NvsValueUint16: 'u16',
    NvsValueInt16: 'i16',
    NvsValueUint32: 'u32',
    NvsValueInt32: 'i32',
    NvsValueUint64: 'u64',
    NvsValueInt64: 'i64',
    NvsValueString: 'string',
    NvsValueBlob: 'blob',
}

nvs_types = {
    'u8': NvsValueUint8,
    'i8': NvsValueInt8,
    'u16': NvsValueUint16,
    'i16': NvsValueInt16,
    'u32': NvsValueUint32,
    'i32': NvsValueInt32,
    'u64': NvsValueUint64,
    'i64': NvsValueInt64,
    'str': NvsValueString,
    'string': NvsValueString,
    'blob': NvsValueBlob,
    'bytes': NvsValueBlob,
}


def _enum_names(enum, prefix: str) -> dict[str, int]:
    """
    Map the values of a protobuf enum to command line names, e.g. `NavKeyPageUp` to `page_up`.
    """
    names = {}
    for name, value in enum.items():
        if value != 0:
            names[re.sub(r'(?<!^)(?=[A-Z])', '_', name.removeprefix(prefix)).lower()] = value
    return names

nav_keys = _enum_names(NavigationKey, 'NavKey')

input_actions = _enum_names(InputAction, 'InputAction')

input_modifiers = {
    'capslock': 1 << 0,
    'shift': 1 << 1,
    'shift_l': 1 << 1,
    'shift_r': 1 << 2,
    'ctrl': 1 << 3,
    'ctrl_l': 1 << 3,
    'ctrl_r': 1 << 4,
    'alt': 1 << 5,
    'alt_l': 1 << 5,
    'alt_r': 1 << 6,
    'super': 1 << 7,
    'super_l': 1 << 7,
    'super_r': 1 << 8,
    'fn': 1 << 9,
    'function': 1 << 9,
}


class BadgelinkError(Exception):
    """
    Superclass of all errors raised by Badgelink.
    """
    def __init__(self, *args):
        super().__init__(*args)

class BadgeError(BadgelinkError):
    """
    Superclass of errors raised by the badge.
    """
    def __init__(self, code: StatusCode, msg: str):
        self.code = code
        super().__init__(msg)

class CommunicationError(BadgelinkError):
    """
    Raised if some communications breakdown occurs, including:
    - CRC32 checksum mismatch;
    - Frame is impossibly short.
    """
    def __init__(self, reason):
        super().__init__(reason)

class DisconnectedError(BadgelinkError):
    """
    Raised if the badge has been disconnected and a request is made.
    """
    def __init__(self):
        super().__init__("Disconnected")

class MalformedResponseError(BadgelinkError):
    """
    Raised by the host when the response is malformed.
    """
    def __init__(self, reason: str = None):
        if reason != None:
            super().__init__("Malformed response: " + str(reason))
        else:
            super().__init__("Malformed response")

class MalformedRequestError(BadgeError):
    """
    Raised by the badge when the request is malformed.
    """
    def __init__(self):
        super().__init__(StatusCode.StatusMalformed, "Malformed request")

class BadgeInternalError(BadgeError):
    """
    Raised by the badge on internal error.
    """
    def __init__(self):
        super().__init__(StatusCode.StatusInternalError, "Badge internal error")

class NotSupportedError(BadgeError):
    """
    Raised by the badge if an unsupported request is made.
    """
    def __init__(self):
        super().__init__(StatusCode.StatusNotSupported, "Request not supported")

class NotFoundError(BadgeError):
    """
    Raised by the badge if a request requires something that was not found.
    """
    def __init__(self, thing: str = None):
        super().__init__(StatusCode.StatusNotFound, f'{thing or "Requested file/resource"} not found')

class IllegalStateError(BadgeError):
    """
    Raised by the badge if a request is illegal in the current state.
    """
    def __init__(self):
        super().__init__(StatusCode.StatusNotFound, "Illegal state")

class NoSpaceError(BadgeError):
    """
    Raised by the badge if out of FLASH space.
    """
    def __init__(self):
        super().__init__(StatusCode.StatusNoSpace, "Out of FLASH space")

class NotEmptyError(BadgeError):
    """
    Raised by the badge if a directory is not empty when the `FsActionRmdir` is used.
    """
    def __init__(self):
        super().__init__(StatusCode.StatusNotEmpty, "Directory not empty")

class IsFileError(BadgeError):
    """
    Raised by the badge if a directory operation is performed on a file.
    """
    def __init__(self):
        super().__init__(StatusCode.StatusIsFile, "Is a file")

class IsDirError(BadgeError):
    """
    Raised by the badge if a file operation is performed on a directory.
    """
    def __init__(self):
        super().__init__(StatusCode.StatusIsDir, "Is a directory")

class ExistsError(BadgeError):
    """
    Raised by the badge if a file or directory already exists.
    """
    def __init__(self):
        super().__init__(StatusCode.StatusExists, "File/directory already exists")


class DualPipeConnection:
    def __init__(self, infd: BinaryIO, outfd: BinaryIO):
        self.infd  = infd
        self.outfd = outfd

    def flush(self):
        self.outfd.flush()

    def write(self, data: bytes):
        self.outfd.write(data)

    def read_all(self) -> bytes:
        return self.infd.read()


class TCPConnection:
    def __init__(self, host: str, port: int):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect((host, port))
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.setblocking(False)

    def flush(self):
        pass

    def write(self, data: bytes):
        self.sock.sendall(data)

    def read_all(self) -> bytes:
        data = b''
        while True:
            try:
                chunk = self.sock.recv(32)
                if not chunk:
                    break
                data += chunk
            except BlockingIOError:
                break
        return data


class BadgelinkConnection:
    """
    Helper class that deals with sending and receiving packets over Badgelink.
    """

    def __init__(self, conn: Serial|BadgeUSB|DualPipeConnection|TCPConnection):
        # Underlying serial bus connection.
        self.conn       = conn
        # Received data buffer.
        self.rxbuf      = b""
        # Serial number counter for requests.
        self.serial_no  = 0
        # Do not dump raw bytes by default.
        self.dump_raw   = False
        
        # Send a zero byte to deliminate from any previous data the badge might have seen.
        self.conn.write(b'\0')
        self.conn.flush()
        # Discard all the bytes previously sent by the badge.
        self.conn.read_all()

        # Send the initial sync packet.
        try:
            self.sync()
        except TimeoutError:
            if not isinstance(self.conn, Serial):
                raise
            # The badge might be in debug mode, where USB exposes the serial/JTAG
            # peripheral for log output instead of Badgelink. Sending this magic
            # string switches the firmware over to Badgelink-over-serial mode.
            self.conn.write(b'BADGESERIAL\n')
            self.conn.flush()
            time.sleep(0.2)
            self.rxbuf = b""
            self.conn.read_all()
            self.sync()
    
    def sync(self, tries = 3):
        """
        Synchronize the serial number between the host and badge.
        """
        self.serial_no = random.randint(0, (1 << 32) - 1)
        last_err = None
        
        for _ in range(tries):
            self.send_packet(Packet(serial=self.serial_no, sync=True))
            try:
                sync_resp = self.recv_packet(0.5)
                if not sync_resp.sync or sync_resp.serial != self.serial_no:
                    raise CommunicationError("Invalid sync")
                return
            except TimeoutError as e:
                last_err = e
        
        raise last_err
    
    def send_frame(self, payload: bytes):
        """
        Encode and send a Badgelink frame.
        
        Raises an error if:
        - `DisconnectedError` if the badge has been disconnected.
        """
        ecc = struct.pack("<I", crc32(payload) & 0xffffffff)
        if self.dump_raw:
            print("TX payload: " + (payload + ecc).hex(' '))
            print("TX frame: " + cobs.encode(payload + ecc).hex(' '))
        try:
            self.conn.write(cobs.encode(payload + ecc))
            self.conn.write(b'\0')
            self.conn.flush()
        except SerialException:
            raise DisconnectedError()
        except USBError:
            raise DisconnectedError()
    
    def send_packet(self, packet: Packet):
        """
        Encode and send a single packet to the badge.
        
        Raises an error if:
        - `ValueError` if the packet is malformed or contains strings that are too long;
        - `DisconnectedError` if the badge has been disconnected.
        """
        self.send_frame(packet.SerializeToString())
    
    def recv_frame(self, timeout = 3) -> bytes:
        """
        Wait to receive a single Badgelink frame.
        
        Raises an error if:
        - `TimeoutError` if the timeout expired;
        - `CommunicationError` if the frame is too short, COBS decoding failed or the CRC32 is incorrect;
        - `DisconnectedError` if the badge has been disconnected.
        """
        # Wait for a frame to be received.
        timeout += time.time()
        while time.time() < timeout:
            self.rxbuf += self.conn.read_all()
            zero = self.rxbuf.find(b'\0')
            if zero != -1:
                break
        if zero == -1:
            raise TimeoutError("Receive timed out")
        buffer = self.rxbuf[:zero]
        self.rxbuf = self.rxbuf[zero+1:]
        
        if self.dump_raw:
            print("RX frame: " + buffer.hex(' '))
        
        # Try to decode the frame.
        if len(buffer) < 7:
            raise CommunicationError("Frame is too short")
        try:
            buffer = cobs.decode(buffer)
        except cobs.DecodeError:
            raise CommunicationError("Failed to decode COBS")
        payload = buffer[:-4]
        
        if self.dump_raw:
            print("RX payload: " + buffer.hex(' '))
        
        # Check the frame's CRC32 checksum.
        ecc_msg    = struct.unpack("<I", buffer[-4:])[0] & 0xffffffff
        ecc_calc   = crc32(payload)
        if ecc_msg != ecc_calc:
            raise CommunicationError(f"CRC32 mismatch; received 0x{ecc_msg:08x}, calculated 0x{ecc_calc:08x}")
        
        return payload
    
    def recv_packet(self, timeout = 3) -> Packet:
        """
        Wait to receive a single packet.
        
        Raises an error if:
        - `TimeoutError` if the timeout expired;
        - `CommunicationError` if the frame is too short, COBS decoding failed or the CRC32 is incorrect;
        - `DisconnectedError` if the badge has been disconnected.
        """
        payload = self.recv_frame(timeout)
        packet = Packet()
        packet.ParseFromString(payload)
        return packet
    
    def simple_request(self, request: Request|FsActionReq|AppfsActionReq|NvsActionReq|Chunk, to_find: str = None, timeout = 1, tries = 3) -> Response:
        """
        Perform a simple request; send one request packet and wait for its response.
        Returns the response data on success.
        
        Raises an error if:
        - `MalformedResponseError` if the response is missing;
        - `BadgeInternalError` if the badge indicated an internal error;
        - `MalformedRequestError` if (the badge indicated that) the request was malformed;
        - `NotSupportedError` if the badge indicated it doesn't support the request;
        - `NotFoundError` if the badge indicated it couldn't find the resource.
        
        If `to_find` is not `None` when `NotFoundError` is raised, the exception message will report `to_find` as the thing that was not found.
        """
        
        # Implicitly convert request type.
        if type(request) == FsActionReq:
            request = Request(fs_action=request)
        elif type(request) == AppfsActionReq:
            request = Request(appfs_action=request)
        elif type(request) == NvsActionReq:
            request = Request(nvs_action=request)
        elif type(request) == Chunk:
            request = Request(upload_chunk=request)
        elif type(request) == StartAppReq:
            request = Request(start_app=request)
        elif type(request) == SetUsbModeReq:
            request = Request(set_usb_mode=request)
        elif type(request) == VersionReq:
            request = Request(version_req=request)
        elif type(request) == DeviceInfoReq:
            request = Request(device_info=request)
        elif type(request) == ScreenshotReq:
            request = Request(screenshot=request)
        elif type(request) == InputEventReq:
            request = Request(input_event=request)
        elif type(request) != Request:
            raise TypeError("Invalid request type")
        
        # Send request packet and wait for response.
        self.serial_no = (self.serial_no + 1) % (1 << 32)
        last_err = None
        for _ in range(tries):
            req_packet = Packet(request=request, serial=self.serial_no)
            self.send_packet(req_packet)
            try:
                resp_packet = self.recv_packet(timeout)
                if resp_packet.sync:
                    self.sync()
                else:
                    last_err = None
                    break
            except TimeoutError as e:
                last_err = e
        
        if last_err:
            raise last_err
        
        # Check for response error conditions.
        if req_packet.serial != resp_packet.serial:
            raise CommunicationError(f"Serial mismatch; received {resp_packet.serial}, expected {req_packet.serial}")
        elif not resp_packet.response:
            raise MalformedResponseError("Packet is missing response")
        match resp_packet.response.status_code:
            case StatusCode.StatusOk: pass
            case StatusCode.StatusInternalError: raise BadgeInternalError()
            case StatusCode.StatusMalformed: raise MalformedRequestError()
            case StatusCode.StatusNotSupported: raise NotSupportedError()
            case StatusCode.StatusNotFound: raise NotFoundError(to_find)
            case StatusCode.StatusIllegalState: raise IllegalStateError()
            case StatusCode.StatusNoSpace: raise NoSpaceError()
            case StatusCode.StatusNotEmpty: raise NotEmptyError()
            case StatusCode.StatusIsFile: raise IsFileError()
            case StatusCode.StatusIsDir: raise IsDirError()
            case StatusCode.StatusExists: raise ExistsError()
            
        return resp_packet.response


class Badgelink:
    CHUNK_MAX_SIZE = 4096
    PROTOCOL_VERSION = 3

    def __init__(self, conn: BadgelinkConnection|BadgeUSB|Serial, force_version1: bool = False):
        if type(conn) != BadgelinkConnection:
            conn = BadgelinkConnection(conn)
        self.conn = conn
        self.def_timeout = 0.25
        self.chunk_timeout = 0.5
        self.xfer_timeout = 10
        self.protocol_version = 1  # Default to v1 for backwards compatibility

        if not force_version1:
            self._negotiate_version()

    def _negotiate_version(self):
        """
        Negotiate protocol version with the badge.
        Sends a VersionReq and handles the response.
        """
        try:
            resp = self.conn.simple_request(
                VersionReq(client_version=self.PROTOCOL_VERSION),
                timeout=self.def_timeout
            )

            if resp.HasField('version_resp'):
                self.protocol_version = resp.version_resp.negotiated_version
                print(f"Negotiated protocol version {self.protocol_version} (server supports v{resp.version_resp.server_version})")
            else:
                # Unexpected response format, fall back to v1
                self.protocol_version = 1
        except NotSupportedError:
            # Server doesn't support version negotiation, use v1
            self.protocol_version = 1
            print("Server uses protocol version 1 (legacy)")
        except TimeoutError:
            # Server didn't respond, use v1
            self.protocol_version = 1
            print("Server uses protocol version 1 (legacy)")
    
    def start_app(self, slug: str, app_arg: str):
        """
        Start an app that is installed on the badge.

        Raises `NotFoundError` if the requested app does not exist.
        """
        self.conn.simple_request(StartAppReq(slug=slug, arg=app_arg), f"App `{slug}`", timeout=self.def_timeout)

    def set_usb_mode(self, mode: 'UsbMode'):
        """
        Switch the badge's USB peripheral between BadgeLink (USB_DEVICE) and
        flash/monitor (USB_DEBUG) mode.

        The badge replies OK before actually switching. Once switched away
        from USB_DEVICE mode the connection will drop, so further requests
        will fail.
        """
        self.conn.simple_request(SetUsbModeReq(mode=mode), timeout=self.def_timeout)
    
    def device_info(self) -> DeviceInfoResp:
        """
        Get device information (firmware versions and hardware identity).

        Raises `NotSupportedError` if the badge firmware doesn't implement this request.
        """
        return self.conn.simple_request(DeviceInfoReq(), timeout=self.def_timeout).device_info_resp

    def screenshot(self, host_path: str) -> ScreenshotResp:
        """
        Capture the contents of the badge's screen and store the image on this computer.
        Returns the image metadata (format, dimensions and size).

        Raises `NotSupportedError` if the badge firmware doesn't implement this request.
        """
        # The badge encodes the image before responding, which can take a moment.
        meta = self.conn.simple_request(ScreenshotReq(), timeout=self.xfer_timeout).screenshot_resp

        data = bytearray()
        progress = -1
        while len(data) < meta.size:
            if len(data) * 100 // meta.size > progress:
                progress = len(data) * 100 // meta.size
                print(f"\033[1GDownloading {progress}%", end='')
                sys.stdout.flush()
            chunk = self.conn.simple_request(Request(xfer_ctrl=XferContinue), timeout=self.chunk_timeout).download_chunk
            if chunk.position != len(data):
                print()
                raise MalformedResponseError("Incorrect chunk position")
            if not chunk.data:
                print()
                raise MalformedResponseError("Empty chunk")
            data += chunk.data
        print()

        # Finalize the transfer.
        self.conn.simple_request(Request(xfer_ctrl=XferFinish), timeout=self.xfer_timeout)

        if (crc32(data) & 0xffffffff) != meta.crc32:
            print(f"CRC32 mismatch! Expected 0x{meta.crc32:08x}, got 0x{crc32(data) & 0xffffffff:08x}")
            raise CommunicationError("CRC32 mismatch")

        with open(host_path, "wb") as fd:
            fd.write(data)
        return meta

    def input_event(self, event: NavigationEvent|KeyboardEvent|ActionEvent|ScancodeEvent):
        """
        Inject an input event into the badge's input event queue, as if it came from the badge's own keyboard or buttons.

        Raises `NotSupportedError` if the badge firmware doesn't implement this request.
        """
        if type(event) == NavigationEvent:
            request = InputEventReq(navigation=event)
        elif type(event) == KeyboardEvent:
            request = InputEventReq(keyboard=event)
        elif type(event) == ActionEvent:
            request = InputEventReq(action=event)
        elif type(event) == ScancodeEvent:
            request = InputEventReq(scancode=event)
        else:
            raise TypeError("Invalid input event type")
        self.conn.simple_request(request, timeout=self.def_timeout)

    def input_key(self, key: 'NavigationKey', modifiers: int = 0, press: bool = True, release: bool = True):
        """
        Press and/or release a navigation key on the badge.
        """
        if press:
            self.input_event(NavigationEvent(key=key, modifiers=modifiers, state=True))
        if release:
            self.input_event(NavigationEvent(key=key, modifiers=modifiers, state=False))

    def input_type(self, text: str, modifiers: int = 0):
        """
        Type text on the badge, sending one keyboard event per character.
        """
        for char in text:
            self.input_event(KeyboardEvent(utf8=char, modifiers=modifiers))

    def input_action(self, action: 'InputAction', press: bool = True, release: bool = True):
        """
        Activate and/or deactivate an input action (such as the power button) on the badge.
        """
        if press:
            self.input_event(ActionEvent(type=action, state=True))
        if release:
            self.input_event(ActionEvent(type=action, state=False))

    def input_scancode(self, scancode: int, press: bool = True, release: bool = True):
        """
        Press and/or release a key on the badge by its PC (set 1) scancode.
        """
        if press:
            self.input_event(ScancodeEvent(scancode=scancode, state=True))
        if release:
            self.input_event(ScancodeEvent(scancode=scancode, state=False))

    def nvs_read(self, namespace: str, key: str, nvs_type: NvsValueType) -> NvsValue:
        """
        Read a value from the badge's NVS (Non-Volatile Storage).
        
        Raises `ValueError` if `namespace` and/or `key` are longer than 16 bytes.
        """
        if type(namespace) != str:
            namespace = str(namespace)
        if type(key) != str:
            key = str(key)
            
        request = NvsActionReq(type=NvsActionRead, namespc=namespace, key=key, read_type=nvs_type)
        
        return self.conn.simple_request(request, f"{nvs_untypes[nvs_type]} entry {repr(namespace)}:{repr(key)}", timeout=self.def_timeout).nvs_resp.rdata
    
    def nvs_write(self, namespace: str, key: str, wdata: NvsValue):
        """
        Write a value to the badge's NVS (Non-Volatile Storage).
        
        Raises `ValueError` if `namespace` and/or `key` are longer than 16 bytes or if `wdata` is a string or blob longer than 4096 bytes.
        """
        if type(namespace) != str:
            namespace = str(namespace)
        if type(key) != str:
            key = str(key)
        
        request = NvsActionReq(type=NvsActionWrite, namespc=namespace, key=key, wdata=wdata)
        self.conn.simple_request(request, timeout=self.def_timeout)
    
    def nvs_list(self, namespace: str = None) -> list[NvsEntry]:
        """
        List the entries in the badge's NVS (Non-Volatile Storage), optionally filtering by namespace.
        
        Raises `ValueError` if `namespace` is longer than 16 bytes.
        """
        if namespace and type(namespace) != str:
            namespace = str(namespace)
        
        offset = 0
        out = []
        
        while True:
            resp = self.conn.simple_request(NvsActionReq(type=NvsActionList, namespc=namespace, list_offset=offset), timeout=self.def_timeout).nvs_resp
            out += list(resp.entries.entries)
            offset += len(resp.entries.entries)
            if offset >= resp.entries.total_entries:
                break
        
        return out
    
    def nvs_delete(self, namespace: str, key: str) -> bool:
        """
        Delete a key/value pair from the badge's NVS (Non-Volatile Storage).
        
        Raises `ValueError` if `namespace` and/or `key` are longer than 16 bytes.
        """
        if type(namespace) != str:
            namespace = str(namespace)
        if type(key) != str:
            key = str(key)
            
        request = Request(nvs_action=NvsActionReq(type=NvsActionDelete, namespc=namespace, key=key))
        self.conn.simple_request(request, f"NVS entry {repr(namespace)}:{repr(key)}", timeout=self.def_timeout) != None
    
    def appfs_list(self) -> list[AppfsMetadata]:
        """
        List all AppFS files as an array of file descriptors.
        """
        resp = self.conn.simple_request(AppfsActionReq(type=FsActionList))
        all_meta = list(resp.appfs_resp.list.list)
        while len(all_meta) < resp.appfs_resp.list.total_size:
            resp = self.conn.simple_request(AppfsActionReq(type=FsActionList, list_offset=len(all_meta)), timeout=self.def_timeout)
            all_meta += list(resp.appfs_resp.list.list)
        return all_meta
    
    def appfs_stat(self, slug: str) -> AppfsMetadata:
        """
        Get AppFS file metadata.
        
        Raises `NotFoundError` if the file does not exist.
        """
        return self.conn.simple_request(AppfsActionReq(type=FsActionStat, slug=slug), timeout=self.def_timeout).appfs_resp.metadata
    
    def appfs_crc32(self, slug: str) -> int:
        """
        Get AppFS file CRC32 checksum.
        
        Raises `NotFoundError` if the file does not exist.
        """
        return self.conn.simple_request(AppfsActionReq(type=FsActionCrc23, slug=slug), timeout=self.def_timeout).appfs_resp.crc32
    
    def appfs_delete(self, slug: str):
        """
        Delete an AppFS file.
        
        Raises `NotFoundError` if the file does not exist.
        """
        self.conn.simple_request(AppfsActionReq(type=FsActionDelete, slug=slug), timeout=self.def_timeout)
    
    def appfs_upload(self, metadata: AppfsMetadata, path: str):
        """
        Upload an AppFS executable.
        """
        with open(path, "rb") as fd:
            # Get size and calculate checksum.
            ecc = 0
            while True:
                chunk = fd.read(1024 * 1024)
                if not len(chunk):
                    break
                ecc = crc32(chunk, ecc)
            size = fd.tell()
            
            # Send initial request.
            metadata.size = size
            print("Erasing...")
            self.conn.simple_request(AppfsActionReq(type=FsActionUpload, metadata=metadata, crc32=ecc), timeout=self.xfer_timeout)
            
            # Initial request succeeded; send remainder of transfer.
            fd.seek(0, os.SEEK_SET)
            progress = -1
            for pos in range(0, size, Badgelink.CHUNK_MAX_SIZE):
                assert pos == fd.tell()
                if self.conn.dump_raw:
                    print(f"Uploading at {pos} ({pos * 100 // size}%)")
                elif pos * 100 // size > progress:
                    progress = pos * 100 // size
                    print(f"\033[1GUploading {progress}%", end='')
                    sys.stdout.flush()
                self.conn.simple_request(Chunk(position=pos, data=fd.read(Badgelink.CHUNK_MAX_SIZE)), timeout=self.chunk_timeout)
            if not self.conn.dump_raw:
                print()
            
            # Finalize the transfer.
            self.conn.simple_request(Request(xfer_ctrl=XferFinish), timeout=self.xfer_timeout)
            print("Done!")
    
    def appfs_download(self, slug: str, path: str):
        """
        Download an AppFS executable.
        """
        with open(path, "wb") as fd:
            # Send initial request.
            meta = self.conn.simple_request(AppfsActionReq(type=FsActionDownload, slug=slug), timeout=self.xfer_timeout).appfs_resp

            # For v1: crc32 is provided upfront
            # For v2: crc32 is 0, will be provided at the end
            expected_crc = meta.crc32 if self.protocol_version == 1 else None

            # Initial request succeeded; receive remainder of transfer.
            fd.seek(0, os.SEEK_SET)
            progress = -1
            pos = 0
            running_crc = 0
            while pos < meta.size:
                assert pos == fd.tell()
                if pos * 100 // meta.size > progress:
                    progress = pos * 100 // meta.size
                    print(f"\033[1GDownloading {progress}%", end='')
                    sys.stdout.flush()
                chunk = self.conn.simple_request(Request(xfer_ctrl=XferContinue), timeout=self.chunk_timeout).download_chunk
                if chunk.position != pos:
                    print()
                    raise MalformedResponseError("Incorrect chunk position")
                fd.write(chunk.data)
                running_crc = crc32(chunk.data, running_crc)
                pos += len(chunk.data)
            print()

            # Finalize the transfer.
            finish_resp = self.conn.simple_request(Request(xfer_ctrl=XferFinish), timeout=self.def_timeout)

            # For v2, the server sends appfs_resp with crc32 at the end
            if self.protocol_version >= 2 and finish_resp.HasField('appfs_resp'):
                expected_crc = finish_resp.appfs_resp.crc32

            # Verify CRC
            if expected_crc is not None:
                if (running_crc & 0xffffffff) != (expected_crc & 0xffffffff):
                    print(f"CRC32 mismatch! Expected 0x{expected_crc:08x}, got 0x{running_crc & 0xffffffff:08x}")
                    raise CommunicationError("CRC32 mismatch")

            print("Done!")
    
    def appfs_usage(self) -> FsUsage:
        """
        Get AppFS usage statistics.
        """
        return self.conn.simple_request(AppfsActionReq(type=FsActionGetUsage), timeout=self.def_timeout).appfs_resp.usage

    def fs_list(self, path: str) -> list[FsDirent]:
        """
        List a directory.
        """
        offset = 0
        out = []
        
        while True:
            resp = self.conn.simple_request(FsActionReq(type=FsActionList, path=path, list_offset=offset), timeout=self.chunk_timeout).fs_resp
            out += list(resp.list.list)
            offset += len(resp.list.list)
            if offset >= resp.list.total_size:
                break
        
        return out
    
    def fs_stat(self, path: str) -> FsStat:
        """
        Get file metadata.
        """
        return self.conn.simple_request(FsActionReq(type=FsActionStat, path=path), timeout=self.def_timeout).fs_resp.stat
    
    def fs_crc32(self, path: str) -> int:
        """
        Get the CRC32 checksum of a file on the badge.
        """
        return self.conn.simple_request(FsActionReq(type=FsActionCrc23, path=path), timeout=self.def_timeout).fs_resp.crc32
    
    def fs_delete(self, path: str):
        """
        Delete a file on the badge.
        """
        self.conn.simple_request(FsActionReq(type=FsActionDelete, path=path), timeout=self.def_timeout)
    
    def fs_usage(self) -> FsUsage:
        """
        Get the badge's filesystem usage statistics.
        """
        return self.conn.simple_request(FsActionReq(type=FsActionGetUsage), timeout=self.def_timeout).fs_resp.usage
    
    def fs_upload(self, badge_path: str, host_path: str):
        """
        Upload a file to the badge.
        """
        with open(host_path, "rb") as fd:
            # Get size and calculate checksum.
            ecc = 0
            while True:
                chunk = fd.read(1024 * 1024)
                if not len(chunk):
                    break
                ecc = crc32(chunk, ecc)
            size = fd.tell()
            
            # Send initial request.
            self.conn.simple_request(FsActionReq(type=FsActionUpload, path=badge_path, crc32=ecc, size=size), timeout=self.xfer_timeout)
            
            # Initial request succeeded; send remainder of transfer.
            fd.seek(0, os.SEEK_SET)
            progress = -1
            for pos in range(0, size, Badgelink.CHUNK_MAX_SIZE):
                assert pos == fd.tell()
                if pos * 100 // size > progress:
                    progress = pos * 100 // size
                    print(f"\033[1GUploading {progress}%", end='')
                    sys.stdout.flush()
                self.conn.simple_request(Chunk(position=pos, data=fd.read(Badgelink.CHUNK_MAX_SIZE)), timeout=self.chunk_timeout)
            print()
            
            # Finalize the transfer.
            self.conn.simple_request(Request(xfer_ctrl=XferFinish), timeout=self.xfer_timeout)
            print("Done!")
    
    def fs_download(self, badge_path: str, host_path: str):
        """
        Download a file from the badge.
        """
        with open(host_path, "wb") as fd:
            # Send initial request.
            meta = self.conn.simple_request(FsActionReq(type=FsActionDownload, path=badge_path), timeout=self.xfer_timeout).fs_resp

            # For v1: crc32 is provided upfront
            # For v2: crc32 is 0, will be provided at the end
            expected_crc = meta.crc32 if self.protocol_version == 1 else None

            # Initial request succeeded; receive remainder of transfer.
            fd.seek(0, os.SEEK_SET)
            progress = -1
            pos = 0
            running_crc = 0
            while pos < meta.size:
                assert pos == fd.tell()
                if pos * 100 // meta.size > progress:
                    progress = pos * 100 // meta.size
                    print(f"\033[1GDownloading {progress}%", end='')
                    sys.stdout.flush()
                chunk = self.conn.simple_request(Request(xfer_ctrl=XferContinue), timeout=self.chunk_timeout).download_chunk
                if chunk.position != pos:
                    print()
                    raise MalformedResponseError("Incorrect chunk position")
                fd.write(chunk.data)
                running_crc = crc32(chunk.data, running_crc)
                pos += len(chunk.data)
            print()

            # Finalize the transfer.
            finish_resp = self.conn.simple_request(Request(xfer_ctrl=XferFinish), timeout=self.xfer_timeout)

            # For v2, the server sends fs_resp with crc32 at the end
            if self.protocol_version >= 2 and finish_resp.HasField('fs_resp'):
                expected_crc = finish_resp.fs_resp.crc32

            # Verify CRC
            if expected_crc is not None:
                if (running_crc & 0xffffffff) != (expected_crc & 0xffffffff):
                    print(f"CRC32 mismatch! Expected 0x{expected_crc:08x}, got 0x{running_crc & 0xffffffff:08x}")
                    raise CommunicationError("CRC32 mismatch")

            print("Done!")
    
    def fs_list_filesystems(self) -> list[FsFilesystemEntry]:
        """
        List every currently-mounted filesystem on the badge with its size and usage.
        """
        resp = self.conn.simple_request(FsActionReq(type=FsActionListFilesystems), timeout=self.def_timeout).fs_resp
        return list(resp.filesystems.filesystems)

    def fs_mkdir(self, path: str):
        """
        Create a directory on the badge.
        """
        self.conn.simple_request(FsActionReq(type=FsActionMkdir, path=path), timeout=self.def_timeout)
    
    def fs_rmdir(self, path: str):
        """
        Remove a directory on the badge.
        """
        self.conn.simple_request(FsActionReq(type=FsActionRmdir, path=path), timeout=self.def_timeout)

    def fs_copy(self, source: str, dest: str):
        """
        Copy a file on the badge.
        """
        self.conn.simple_request(FsActionReq(type=FsActionCopy, path=source, dest_path=dest), timeout=self.xfer_timeout)

    def fs_rename(self, source: str, dest: str):
        """
        Move/rename a file on the badge.
        """
        self.conn.simple_request(FsActionReq(type=FsActionRename, path=source, dest_path=dest), timeout=self.xfer_timeout)


if __name__ == "__main__":
    def todo():
        print("Not supported by this script yet")
        sys.exit(33)
    
    def nvs_ns(val: str):
        if not val:
            raise ArgumentTypeError("NVS namespace/key cannot be empty")
        elif len(val.encode()) > 15:
            raise ArgumentTypeError("NVS namespace/key cannot be longer than 15 bytes")
        elif '\0' in val:
            raise ArgumentTypeError("NVS namespace/key cannot contain null bytes")
        else:
            if not val.isprintable() or ' ' in val:
                print(f"Warning: NVS namespace/key {repr(val)} is suspicious")
            return val
    
    def app_arg(val: str):
        if not val:
            return None
        elif len(val.encode()) > 127:
            raise ArgumentTypeError("App argument cannot be longer than 127 bytes")
        elif '\0' in val:
            raise ArgumentTypeError("App argument cannot contain null bytes")
        else:
            if not val.isprintable() or ' ' in val:
                print(f"Warning: App argument {repr(val)} is suspicious")
            return val
    
    def appfs_slug(val: str):
        if not val:
            raise ArgumentTypeError("AppFS slug cannot be empty")
        elif len(val.encode()) > 47:
            raise ArgumentTypeError("AppFS slug cannot be longer than 47 bytes")
        elif '\0' in val:
            raise ArgumentTypeError("AppFS slug cannot contain null bytes")
        else:
            if not val.isprintable() or ' ' in val:
                print(f"Warning: AppFS slug {repr(val)} is suspicious")
            return val
    
    def appfs_title(val: str):
        if not val:
            raise ArgumentTypeError("AppFS title cannot be empty")
        elif len(val.encode()) > 63:
            raise ArgumentTypeError("AppFS title cannot be longer than 63 bytes")
        elif '\0' in val:
            raise ArgumentTypeError("AppFS title cannot contain null bytes")
        else:
            return val
    
    def appfs_ver(val: str):
        try:
            val = int(val)
            if val < 0 or val > 65535:
                raise ValueError()
            return val
        except ValueError:
            raise ArgumentTypeError("NVS version must be an integer from 0 to 65535")
    
    def input_modifier_list(val: str):
        mask = 0
        for name in re.split(r'[,+]', val):
            name = name.strip().lower()
            if name not in input_modifiers:
                raise ArgumentTypeError(f"Unknown modifier {repr(name)}; choose from {', '.join(input_modifiers)}")
            mask |= input_modifiers[name]
        return mask

    def input_text(val: str):
        if not val:
            raise ArgumentTypeError("Text cannot be empty")
        for char in val:
            if char == '\0':
                raise ArgumentTypeError("Text cannot contain null bytes")
            elif len(char.encode()) > 6:
                raise ArgumentTypeError(f"Character {repr(char)} is longer than 6 bytes in UTF-8")
        return val

    def input_scancode(val: str):
        try:
            val = int(val, 0)
            if val < 0 or val > 0xffff:
                raise ValueError()
            return val
        except ValueError:
            raise ArgumentTypeError("Scancode must be an integer from 0 to 0xffff")

    def fs_path(val: str):
        if '\0' in val:
            raise ArgumentTypeError("File path cannot contain null bytes")
        elif len(val.encode()) > 1023:
            raise ArgumentTypeError("File path cannot exceed 1023 bytes")
        else:
            return val
    
    def parse_nvs_value(type: str, value: str, file: bool) -> NvsValue:
        if nvs_types[type] == NvsValueBlob:
            # Blob / bytes value.
            if file:
                try:
                    fd = open(value, "rb")
                    val = NvsValue(type=NvsValueBlob, blobval=fd.read())
                    fd.close()
                    return val
                except FileNotFoundError as e:
                    print(*e.args)
                    sys.exit(1)
            else:
                return NvsValue(type=NvsValueBlob, blobval=value.encode())
        
        if file:
            # Load from file for non-bytes.
            try:
                fd = open(value, "r")
                value = fd.read()
                fd.close()
            except FileNotFoundError as e:
                print(*e.args)
                sys.exit(1)
        
        if nvs_types[type] == NvsValueString:
            # String values.
            if len(value.encode()) > 4095:
                print("NVS strings can't be longer than 4095 bytes")
                sys.exit(1)
            return NvsValue(type=NvsValueString, stringval=value)
        
        try:
            # Numeric types.
            range = num_ranges[type]
            value = int(value)
            if value < range[0] or value > range[1]:
                raise ValueError()
            return NvsValue(type=nvs_types[type], numericval=value & ((1<<64)-1))
        except ValueError:
            print(f"NVS {type} must be an integer from {range[0]} to {range[1]}")
            sys.exit(1)
    
    def print_table(header: list[str], rows: list[list[str]]):
        max_width = [len(s) for s in header]
        
        # Calculate widths.
        for row in rows:
            for i in range(len(max_width)):
                max_width[i] = max(max_width[i], len(row[i]))
        
        def print_row(row: list[str]):
            print(" | ".join(row[i].ljust(max_width[i]) for i in range(len(row))))
        
        # Print header.
        print_row(header)
        print("-+-".join('-' * max_width[i] for i in range(len(max_width))))
        for row in rows:
            print_row(row)
    
    num_ranges = {
        'u8': (0, 255),
        'i8': (-128, 127),
        'u16': (0, 65535),
        'i16': (-32768, 32767),
        'u32': (0, 4294967295),
        'i32': (-2147483648, 2147483647),
        'u64': (0, 18446744073709551615),
        'i64': (-9223372036854775808, 9223372036854775807),
    }
    
    parser = ArgumentParser(description="Programming an maintenance tool for Badge.Team badges")
    parser.add_argument("--dump-raw-bytes", action="store_true", default=False)
    parser.add_argument("--port", action="store", default=None)
    parser.add_argument("--inpipe", action="store", default=None)
    parser.add_argument("--outpipe", action="store", default=None)
    parser.add_argument("--timeout", action="store", default=0.25, type=float)
    parser.add_argument("--chunk-timeout", action="store", default=0.5, type=float)
    parser.add_argument("--xfer-timeout", action="store", default=10, type=float)
    parser.add_argument("--tcp", action="store", default=None, metavar="HOST:PORT",
                        help="Connect via TCP proxy instead of USB (e.g., localhost:4002)")
    parser.add_argument("--version1", action="store_true", default=False,
                        help="Force protocol version 1 (legacy mode, skip version negotiation)")
    subparsers = parser.add_subparsers(required=True, dest="request")
    
    # ==== Help texts ==== #
    if 1:
        help_host_file  = "Path to a file on this computer"
        help_badge_file = "Path to a file on the badge"
        
        if 1:
            help_start              = "Start an app that is installed on the badge"
            help_start_slug         = "ID of the app to start"
            help_start_arg          = "Argument to pass to the app being started"

        if 1:
            help_info               = "Show device information (firmware versions and hardware identity)"

        if 1:
            help_screenshot         = "Save an image of the badge's screen contents to this computer"
            help_screenshot_file    = "Path to store the PNG image at (default: screenshot-<date>-<time>.png)"

        if 1:
            help_input              = "Emulate key presses and other input events on the badge"
            help_input_key          = "Press and release a navigation key"
            help_input_key_key      = "The navigation key"
            help_input_type         = "Type text, sending one keyboard event per character"
            help_input_type_text    = "The text to type"
            help_input_action       = "Activate and deactivate an input action"
            help_input_action_type  = "The input action"
            help_input_scancode     = "Press and release a key by its PC (set 1) scancode"
            help_input_scancode_code = "The scancode, e.g. 0x1c for enter"
            help_input_modifiers    = f"Comma-separated modifiers held during the event ({', '.join(input_modifiers)})"
            help_input_press        = "Only send the press event (keeps the key held down)"
            help_input_release      = "Only send the release event"

        if 1:
            help_mode               = "Switch the badge's USB peripheral mode"
            help_mode_target        = "Target mode: 'usb'/'debug' for flash/monitor, 'device'/'badgelink' for BadgeLink"
        
        if 1:
            help_nvs                = "Read or write the settings (ESP NVS)"
            help_nvs_read           = "Read a single value"
            help_nvs_read_file      = "Instead of printing, store the read data to this file"
            help_nvs_write          = "Write a single value"
            help_nvs_write_file     = "Interpret `value` as a file, parsing the file's contents"
            help_nvs_write_value    = "The value to write"
            help_nvs_list           = "List all entries or entries in a namespace"
            help_nvs_delete         = "Delete an entry"
            help_nvs_ns             = "Acts like a directory"
            help_nvs_key            = "The name associated with a setting"
            help_nvs_type           = "The type of the setting"
        
        if 1:
            help_appfs              = "Manage AppFS apps"
            help_appfs_list         = "List all AppFS apps"
            help_appfs_stat         = "Show details about an AppFS app"
            help_appfs_crc32        = "Show the CRC32 checksum of an AppFS app"
            help_appfs_delete       = "Delete an AppFS app from the badge"
            help_appfs_upload       = "Upload an AppFS app to the badge"
            help_appfs_download     = "Download an AppFS app from the badge"
            help_appfs_usage        = "Show usage statistics of AppFS"
            help_appfs_slug         = "ID of the AppFS app"
            help_appfs_title        = "Title of the AppFS app"
            help_appfs_version      = "Version number of the AppFS app"
        
        if 1:
            help_fs             = "Manage files on the badge"
            help_fs_list        = "List files in a directory on the badge"
            help_fs_stat        = "Show details about a file/directory on the badge"
            help_fs_crc32       = "Show the CRC32 checksum of a file on the badge"
            help_fs_delete      = "Delete a file from the badge"
            help_fs_mkdir       = "Make a directory on the badge"
            help_fs_rmdir       = "Remove an empty directory from the badge"
            help_fs_upload      = "Upload a file to the badge"
            help_fs_download    = "Download a file from the badge"
            help_fs_usage       = "Show filesystem usage statistics"
            help_fs_cp          = "Copy a file on the badge"
            help_fs_mv          = "Move/rename a file on the badge"
            help_fs_info        = "List every currently-mounted filesystem with its size and usage"
    
    # ==== Start app parser ==== #
    if 1:
        p_start = subparsers.add_parser("start", help=help_start)
        p_start.add_argument("slug", type=appfs_slug, help=help_start_slug)
        p_start.add_argument("app_arg", type=app_arg, nargs="?", default="", help=help_start_arg)

    # ==== Device info parser ==== #
    if 1:
        p_info = subparsers.add_parser("info", help=help_info)

    # ==== Screenshot parser ==== #
    if 1:
        p_screenshot = subparsers.add_parser("screenshot", help=help_screenshot)
        p_screenshot.add_argument("file", nargs="?", default=None, help=help_screenshot_file)

    # ==== Input parsers ==== #
    if 1:
        p_input = subparsers.add_parser("input", help=help_input)
        sub_input = p_input.add_subparsers(required=True, dest="action")

        def add_press_release(parser):
            group = parser.add_mutually_exclusive_group()
            group.add_argument("--press", action="store_true", help=help_input_press)
            group.add_argument("--release", action="store_true", help=help_input_release)

        p_input_key = sub_input.add_parser("key", help=help_input_key)
        p_input_key.add_argument("key", choices=nav_keys.keys(), metavar="key", help=f"{help_input_key_key}: {', '.join(nav_keys)}")
        p_input_key.add_argument("--modifiers", type=input_modifier_list, default=0, help=help_input_modifiers)
        add_press_release(p_input_key)

        p_input_type = sub_input.add_parser("type", help=help_input_type)
        p_input_type.add_argument("text", type=input_text, help=help_input_type_text)

        p_input_action = sub_input.add_parser("action", help=help_input_action)
        p_input_action.add_argument("type", choices=input_actions.keys(), help=help_input_action_type)
        add_press_release(p_input_action)

        p_input_scancode = sub_input.add_parser("scancode", help=help_input_scancode)
        p_input_scancode.add_argument("scancode", type=input_scancode, help=help_input_scancode_code)
        add_press_release(p_input_scancode)

    # ==== USB mode parser ==== #
    if 1:
        p_mode = subparsers.add_parser("mode", help=help_mode)
        p_mode.add_argument("target", choices=["usb", "debug", "device", "badgelink"], help=help_mode_target)
    
    # ==== NVS parsers ==== #
    if 1:
        p_nvs = subparsers.add_parser("nvs", help=help_nvs)
        sub_nvs = p_nvs.add_subparsers(required=True, dest="action")
        
        p_nvs_read = sub_nvs.add_parser("read", help=help_nvs_read)
        p_nvs_read.add_argument("namespace", type=nvs_ns)
        p_nvs_read.add_argument("key", type=nvs_ns)
        p_nvs_read.add_argument("type", choices=nvs_types.keys())
        
        p_nvs_write = sub_nvs.add_parser("write", help=help_nvs_write)
        p_nvs_write.add_argument("namespace", type=nvs_ns, help=help_nvs_ns)
        p_nvs_write.add_argument("key", type=nvs_ns, help=help_nvs_key)
        p_nvs_write.add_argument("type", choices=nvs_types.keys(), help=help_nvs_type)
        p_nvs_write.add_argument("value", help=help_nvs_write_value)
        p_nvs_write.add_argument("--file", action="store_true", help=help_nvs_write_file)
        
        p_nvs_list = sub_nvs.add_parser("list", help=help_nvs_list)
        p_nvs_list.add_argument("namespace", type=nvs_ns, nargs='?', help=help_nvs_ns)
        
        p_nvs_delete = sub_nvs.add_parser("delete", help=help_nvs_delete)
        p_nvs_delete.add_argument("namespace", type=nvs_ns, help=help_nvs_ns)
        p_nvs_delete.add_argument("key", type=nvs_ns, help=help_nvs_key)
    
    # ==== AppFS parsers ==== #
    if 1:
        p_appfs = subparsers.add_parser("appfs", help=help_appfs)
        sub_appfs = p_appfs.add_subparsers(required=True, dest="action")
        
        p_appfs_list = sub_appfs.add_parser("list", help=help_appfs_list)
        
        p_appfs_stat = sub_appfs.add_parser("stat", help=help_appfs_stat)
        p_appfs_stat.add_argument("slug", type=appfs_slug, help=help_appfs_slug)
        
        p_appfs_crc32 = sub_appfs.add_parser("crc32", help=help_appfs_crc32)
        p_appfs_crc32.add_argument("slug", type=appfs_slug, help=help_appfs_slug)
        
        p_appfs_delete = sub_appfs.add_parser("delete", help=help_appfs_delete)
        p_appfs_delete.add_argument("slug", type=appfs_slug, help=help_appfs_slug)
        
        p_appfs_upload = sub_appfs.add_parser("upload", help=help_appfs_upload)
        p_appfs_upload.add_argument("slug", type=appfs_slug, help=help_appfs_slug)
        p_appfs_upload.add_argument("title", type=appfs_title, help=help_appfs_title)
        p_appfs_upload.add_argument("version", type=appfs_ver, help=help_appfs_version)
        p_appfs_upload.add_argument("file", help=help_host_file)
        
        p_appfs_download = sub_appfs.add_parser("download", help=help_appfs_download)
        p_appfs_download.add_argument("slug", type=appfs_slug, help=help_appfs_slug)
        p_appfs_download.add_argument("file", help=help_host_file)
        
        p_appfs_usage = sub_appfs.add_parser("usage", help=help_appfs_usage)
    
    # ==== FS parsers ==== #
    if 1:
        p_fs = subparsers.add_parser("fs")
        sub_fs = p_fs.add_subparsers(required=True, dest="action")
        
        p_fs_list = sub_fs.add_parser("list", help=help_fs_list)
        p_fs_list.add_argument("file", type=fs_path, default='/', nargs='?', help=help_badge_file)
        
        p_fs_stat = sub_fs.add_parser("stat", help=help_fs_stat)
        p_fs_stat.add_argument("file", type=fs_path, help=help_badge_file)
        
        # p_fs_crc32 = sub_fs.add_parser("crc32", help=help_fs_crc32)
        # p_fs_crc32.add_argument("file", type=fs_path, help=help_badge_file)
        
        p_fs_delete = sub_fs.add_parser("delete", help=help_fs_delete)
        p_fs_delete.add_argument("file", type=fs_path, help=help_badge_file)
        
        p_fs_mkdir = sub_fs.add_parser("mkdir", help=help_fs_mkdir)
        p_fs_mkdir.add_argument("file", type=fs_path, help=help_badge_file)
        
        p_fs_mkdir = sub_fs.add_parser("rmdir", help=help_fs_rmdir)
        p_fs_mkdir.add_argument("file", type=fs_path, help=help_badge_file)
        
        p_fs_upload = sub_fs.add_parser("upload", help=help_fs_upload)
        p_fs_upload.add_argument("badge_file", type=fs_path, help=help_badge_file)
        p_fs_upload.add_argument("host_file", help=help_host_file)
        
        p_fs_download = sub_fs.add_parser("download", help=help_fs_download)
        p_fs_download.add_argument("badge_file", type=fs_path, help=help_badge_file)
        p_fs_download.add_argument("host_file", help=help_host_file)
        
        # p_fs_usage = sub_fs.add_parser("usage", help=help_fs_usage)

        p_fs_cp = sub_fs.add_parser("cp", help=help_fs_cp)
        p_fs_cp.add_argument("source", type=fs_path, help="Source file path on badge")
        p_fs_cp.add_argument("dest", type=fs_path, help="Destination file path on badge")

        p_fs_mv = sub_fs.add_parser("mv", help=help_fs_mv)
        p_fs_mv.add_argument("source", type=fs_path, help="Source file path on badge")
        p_fs_mv.add_argument("dest", type=fs_path, help="Destination file path on badge")

        p_fs_info = sub_fs.add_parser("info", help=help_fs_info)

    # ==== Implementations ==== #
    args = parser.parse_args()
    
    conn_opts = sum(x is not None for x in [args.port, args.tcp, args.inpipe])
    if conn_opts > 1:
        print(f"{sys.argv[0]}: error: --port, --tcp, and --inpipe/--outpipe are mutually exclusive")
        sys.exit(1)
    if args.inpipe != None and args.outpipe == None:
        print(f"{sys.argv[0]}: error: --inpipe without --outpipe")
        sys.exit(1)
    elif args.outpipe != None and args.inpipe == None:
        print(f"{sys.argv[0]}: error: --outpipe without --inpipe")
        sys.exit(1)

    try:
        if args.port:
            port = Serial(port=args.port, baudrate=115200)
        elif args.tcp:
            tcp_host, tcp_port = args.tcp.rsplit(':', 1)
            port = TCPConnection(tcp_host, int(tcp_port))
        elif args.inpipe:
            infd = open(args.inpipe, "rb")
            outfd = open(args.outpipe, "wb")
            os.set_blocking(infd.fileno(), False)
            port = DualPipeConnection(infd, outfd)
        else:
            port = BadgeUSB()
    except FileNotFoundError:
        print("Badge not found. Make sure that your badge is connected, powered on and in USB mode. To place your badge in USB mode, go to the launcher home screen and press the purple diamond. Verify that a USB icon is shown in the top right, next to the battery")
        sys.exit(1)
    except (ConnectionRefusedError, OSError) as e:
        print(f"Failed to connect to TCP proxy: {e}")
        sys.exit(1)
    
    try:
        link = Badgelink(port, force_version1=args.version1)
        link.conn.dump_raw = args.dump_raw_bytes
        link.def_timeout = args.timeout
        link.chunk_timeout = args.chunk_timeout
        link.xfer_timeout = args.xfer_timeout
        
        if args.request == "start":
            link.start_app(args.slug, args.app_arg)

        elif args.request == "info":
            info = link.device_info()
            print(f"Board name:            {info.board_name}")
            print(f"Launcher version:      {info.launcher_version}")
            print(f"Radio firmware:        {info.radio_firmware_version}")
            print(f"Coprocessor firmware:  {info.coprocessor_firmware_version}")
            if info.HasField('identity'):
                identity = info.identity
                print("Hardware identity:")
                print(f"  Name:        {identity.name}")
                print(f"  Vendor:      {identity.vendor}")
                print(f"  Revision:    {identity.revision}")
                print(f"  Color:       {identity.color}")
                print(f"  Region:      {identity.region}")
                print(f"  LoRa module: {identity.lora_module}")
                print(f"  LCD type:    {identity.lcd_type}")
                print(f"  UID:         {identity.uid.hex()}")
                print(f"  MAC:         {identity.mac.hex(':')}")
                print(f"  WAVER rev:   {identity.waver_rev_major}.{identity.waver_rev_minor}")

        elif args.request == "screenshot":
            host_file = args.file or datetime.now().strftime("screenshot-%Y%m%d-%H%M%S.png")
            meta = link.screenshot(host_file)
            print(f"Saved {meta.width}x{meta.height} {ImageFormat.Name(meta.format).removeprefix('ImageFormat').upper()} image ({meta.size} bytes) to {host_file}")

        elif args.request == "input":
            press   = not getattr(args, "release", False)
            release = not getattr(args, "press", False)
            if args.action == "key":
                link.input_key(nav_keys[args.key], args.modifiers, press, release)
            elif args.action == "type":
                link.input_type(args.text)
            elif args.action == "action":
                link.input_action(input_actions[args.type], press, release)
            elif args.action == "scancode":
                link.input_scancode(args.scancode, press, release)
            else:
                todo()

        elif args.request == "mode":
            target_mode = UsbModeDebug if args.target in ("usb", "debug") else UsbModeDevice
            link.set_usb_mode(target_mode)
            
        elif args.request == "nvs":
            # ==== NVS implementations ==== #
            if args.action == "read":
                value = link.nvs_read(args.namespace, args.key, nvs_types[args.type])
                print(value)
                if value.type == NvsValueString:
                    print(repr(value.stringval))
                elif value.type == NvsValueBlob:
                    print(repr(value.blobval))
                elif int(value.type) & 1 and value.numericval & (1 << 63):
                    print(f"{nvs_untypes[value.type]}: -{(((1 << 64) - 1) ^ value.numericval) + 1}")
                else:
                    print(f"{nvs_untypes[value.type]}: {value.numericval}")
                
            elif args.action == "delete":
                link.nvs_delete(args.namespace, args.key)
                
            elif args.action == "write":
                link.nvs_write(args.namespace, args.key, parse_nvs_value(args.type, args.value, args.file))
                
            elif args.action == "list":
                entries = link.nvs_list(args.namespace)
                print_table(["namespace", "key", "type"], [[e.namespc, e.key, nvs_untypes[e.type]] for e in entries])
            
            else:
                todo()
        
        elif args.request == "appfs":
            # ==== AppFS implementations ==== #
            if args.action == "list":
                entries = link.appfs_list()
                if entries:
                    print_table(["slug", "title", "version", "size"], [[e.slug, e.title, str(e.version), f"{e.size//1024}K"] for e in entries])
            
            elif args.action == "stat":
                metadata = link.appfs_stat(args.slug)
                print(f"Slug:    {metadata.slug}")
                print(f"Title:   {metadata.title}")
                print(f"Version: {metadata.version}")
                print(f"Size:    {metadata.size}")
            
            elif args.action == "crc32":
                print(f"0x{link.appfs_crc32(args.slug):08x}")
            
            elif args.action == "delete":
                link.appfs_delete(args.slug)
            
            elif args.action == "upload":
                link.appfs_upload(AppfsMetadata(slug=args.slug, title=args.title, version=args.version), args.file)
            
            elif args.action == "download":
                link.appfs_download(args.slug, args.file)
            
            elif args.action == "usage":
                usage = link.appfs_usage()
                print(f"Usage: {usage.used//1024}K / {usage.size//1024}K ({usage.used/usage.size*100:.1f}%)")
            
            else:
                todo()
        
        elif args.request == "fs":
            # ==== FS implementations ==== #
            if args.action == "list":
                entries = link.fs_list(args.file)
                if entries:
                    print_table(["type", "path"], [["dir" if e.is_dir else "file", e.name] for e in entries])
            
            elif args.action == "stat":
                stat = link.fs_stat(args.file)
                print(f'Type:     {"directory" if stat.is_dir else "file"}')
                print(f"Size:     {stat.size}")
                print(f"Created:  {datetime.fromtimestamp(stat.ctime / 1000)}")
                print(f"Modified: {datetime.fromtimestamp(stat.mtime / 1000)}")
                print(f"Accessed: {datetime.fromtimestamp(stat.atime / 1000)}")
            
            elif args.action == "crc32":
                print(f"0x{link.fs_crc32(args.file):08x}")
            
            elif args.action == "delete":
                link.fs_delete(args.file)
            
            elif args.action == "mkdir":
                link.fs_mkdir(args.file)
            
            elif args.action == "rmdir":
                link.fs_rmdir(args.file)
            
            elif args.action == "upload":
                link.fs_upload(args.badge_file, args.host_file)
            
            elif args.action == "download":
                link.fs_download(args.badge_file, args.host_file)
            
            elif args.action == "usage":
                todo()

            elif args.action == "cp":
                link.fs_copy(args.source, args.dest)

            elif args.action == "mv":
                link.fs_rename(args.source, args.dest)

            elif args.action == "info":
                entries = link.fs_list_filesystems()
                if entries:
                    print_table(["filesystem", "used", "size", "use%"], [
                        [e.name, f"{e.used//1024}K", f"{e.size//1024}K", f"{e.used/e.size*100:.1f}%" if e.size else "n/a"]
                        for e in entries
                    ])

            else:
                todo()
        
    except (BadgelinkError, FileNotFoundError) as e:
        print(*e.args)
        sys.exit(1)
