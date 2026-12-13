#!/usr/bin/env python3
"""Records a scan with NeXDaTaS without a scan control system.

The components and datasources of the current profile of an NXSRecSelector
with the ``null`` backend (property ``Backend``) give the XML configuration,
NXSDataWriter runs the datasources and writes the file.  The client provides
the values of the CLIENT datasources, i.e. of its own channels, in JSON
records.

Usage: python3 null_backend_scan.py <selector device> <file name>
                                    [npoints] [scan number]

e.g. python3 null_backend_scan.py p09/nxsrecselector/null /tmp/scan.nxs 5

The scan is written into the entry scan_<scan number>, e.g. scan_00001.
Further scans are appended to the same file.  Without a scan number the
next free one is used if h5py can read the file, otherwise 1.
"""

import datetime
import json
import os
import re
import sys
import time

import tango

from nxsrecconfig.WriterConfiguration import WriterConfiguration


def now():
    """ current time in the ISO 8601 format

    :returns: current time
    :rtype: :obj:`str`
    """
    return datetime.datetime.now().astimezone().isoformat()


def next_scan_number(filename):
    """ provides the next free scan number of a file

    :param filename: file name
    :type filename: :obj:`str`
    :returns: one more than the highest scan_<number> entry, or 1
    :rtype: :obj:`int`
    """
    if not os.path.isfile(filename):
        return 1
    try:
        import h5py
        with h5py.File(filename, "r") as fl:
            numbers = [int(name[5:]) for name in fl.keys()
                       if re.fullmatch(r"scan_[0-9]+", name)]
    except Exception as e:
        sys.stderr.write("Warning: cannot read %s: %s\n" % (filename, e))
        return 1
    return max(numbers, default=0) + 1


def wait_while_running(writer, timeout=300.0):
    """ waits until the writer has finished its last command

    A command may still run in the writer after a client timeout.  The
    writer does not answer while it runs the command, so a timeout of the
    state request means that it is still busy.

    :param writer: NXSDataWriter device proxy
    :type writer: :class:`tango.DeviceProxy`
    :param timeout: maximal waiting time in seconds
    :type timeout: :obj:`float`
    """
    start = time.time()
    while time.time() - start < timeout:
        try:
            if writer.state() != tango.DevState.RUNNING:
                return
        except tango.CommunicationFailed:
            pass
        time.sleep(0.1)


def configuration(selector, filename, serialno, title, npoints, channels):
    """ creates the XML configuration of the current profile

    :param selector: NXSRecSelector device proxy
    :type selector: :class:`tango.DeviceProxy`
    :param filename: file name
    :type filename: :obj:`str`
    :param serialno: scan number
    :type serialno: :obj:`int`
    :param title: scan title
    :type title: :obj:`str`
    :param npoints: number of scan points
    :type npoints: :obj:`int`
    :param channels: names and dtypes of the channels recorded at every
                     scan point
    :type channels: :obj:`dict` <:obj:`str`, :obj:`str`>
    :returns: XML configuration and user data of CLIENT datasources
    :rtype: (:obj:`str`, :obj:`dict` <:obj:`str`, `any`>)
    """
    wc = WriterConfiguration(selector)
    # the profile settings of the selector, e.g. selected components
    wc.command("fetchProfile")
    wc.conf = wc.serverVar("profileConfiguration", {}, True)
    # variables of the configuration, e.g. $var.serialno
    wc.variables.update({
        "serialno": "_%05i" % serialno,
        "scan_id": serialno,
        "scan_title": title,
        "filename": filename,
        "npoints": npoints,
    })
    userdata = wc.confVar("UserData", None, True)
    userdata = dict(userdata) if isinstance(userdata, dict) else {}
    # STEP channels, written by the dynamic component
    # if no component of the profile writes them
    envrec = {"datadesc": [
        {"name": name, "shape": [], "dtype": dtype}
        for name, dtype in channels.items()]}
    try:
        xml = wc.create(envrec, userdata)
    finally:
        # the XML configuration contains the dynamic component
        wc.removeDynamicComponent()
    return xml, userdata


def main():
    """ main function
    """
    try:
        selectorname, filename = sys.argv[1:3]
        npoints = int(sys.argv[3]) if len(sys.argv) > 3 else 5
        serialno = int(sys.argv[4]) if len(sys.argv) > 4 \
            else next_scan_number(filename)
    except ValueError:
        print(__doc__)
        sys.exit(1)
    selector = tango.DeviceProxy(selectorname)
    title = "null_backend_scan %s" % npoints
    channels = {"point_nb": "int64", "signal": "float64"}

    writername = selector.WriterDevice
    if not writername:
        sys.exit("Error: the WriterDevice of %s is not set" % selectorname)

    xml, userdata = configuration(
        selector, filename, serialno, title, npoints, channels)

    writer = tango.DeviceProxy(writername)
    writer.set_timeout_millis(30000)
    fileopen = entryopen = False
    end_reason = "FAILED"
    try:
        writer.Init()
        writer.FileName = filename
        writer.OpenFile()
        fileopen = True
        writer.XMLSettings = xml

        # INIT datasources run at OpenEntry,
        # the record contains the default client data of the selector
        init = dict(userdata)
        init.update({
            "serialno": serialno,
            "scan_title": title,
            "title": title,
            "filename": filename,
            "npoints": npoints,
            "start_time": now(),
        })
        writer.JSONRecord = json.dumps({"data": init})
        writer.OpenEntry()
        entryopen = True

        # STEP datasources run at every Record
        for point in range(npoints):
            values = {"point_nb": point, "signal": 0.5 * point * point}
            writer.Record(json.dumps({"data": values}))
        end_reason = "SUCCESS"
    finally:
        # the entry and the file are closed also after an error;
        # errors of the closing are reported without hiding the first one
        try:
            wait_while_running(writer)
            if entryopen:
                # FINAL datasources run at CloseEntry
                writer.JSONRecord = json.dumps(
                    {"data": {"end_time": now(), "end_reason": end_reason}})
                writer.CloseEntry()
        except Exception as e:
            sys.stderr.write("Error: CloseEntry failed: %s\n" % e)
        try:
            if fileopen:
                wait_while_running(writer)
                writer.CloseFile()
        except Exception as e:
            sys.stderr.write("Error: CloseFile failed: %s\n" % e)
    print("written scan_%05i into %s" % (serialno, filename))


if __name__ == "__main__":
    main()
