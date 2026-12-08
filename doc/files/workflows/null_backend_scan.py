#!/usr/bin/env python3
"""Records a scan with NeXDaTaS without a scan control system.

The components and datasources of the current profile of an NXSRecSelector
with the ``null`` backend (property ``Backend``) give the XML configuration,
NXSDataWriter runs the datasources and writes the file.  The client provides
the values of the CLIENT datasources, i.e. of its own channels, in JSON
records.

Usage: python3 null_backend_scan.py <selector device> <file name> [npoints]

e.g. python3 null_backend_scan.py p09/nxsrecselector/null /tmp/scan_00001.nxs
"""

import datetime
import json
import sys

import tango

from nxsrecconfig.WriterConfiguration import WriterConfiguration


def now():
    """ current time in the ISO 8601 format

    :returns: current time
    :rtype: :obj:`str`
    """
    return datetime.datetime.now().astimezone().isoformat()


def configuration(selector, filename, serialno, title, channels):
    """ creates the XML configuration of the current profile

    :param selector: NXSRecSelector device proxy
    :type selector: :class:`tango.DeviceProxy`
    :param filename: file name
    :type filename: :obj:`str`
    :param serialno: scan number
    :type serialno: :obj:`int`
    :param title: scan title
    :type title: :obj:`str`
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
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    selector = tango.DeviceProxy(sys.argv[1])
    filename = sys.argv[2]
    npoints = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    serialno = 1
    title = "null_backend_scan %s" % npoints
    channels = {"point_nb": "int64", "signal": "float64"}

    xml, userdata = configuration(
        selector, filename, serialno, title, channels)

    writer = tango.DeviceProxy(selector.WriterDevice)
    writer.set_timeout_millis(30000)
    writer.Init()
    writer.FileName = filename
    writer.OpenFile()
    writer.XMLSettings = xml

    # INIT datasources run at OpenEntry
    init = dict(userdata)
    init.update({"serialno": serialno, "title": title,
                 "start_time": now()})
    writer.JSONRecord = json.dumps({"data": init})
    writer.OpenEntry()

    # STEP datasources run at every Record
    for point in range(npoints):
        values = {"point_nb": point, "signal": 0.5 * point * point}
        writer.Record(json.dumps({"data": values}))

    # FINAL datasources run at CloseEntry
    writer.JSONRecord = json.dumps(
        {"data": {"end_time": now(), "end_reason": "SUCCESS"}})
    writer.CloseEntry()
    writer.CloseFile()
    print("written %s" % filename)


if __name__ == "__main__":
    main()
