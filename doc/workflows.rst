Scan workflows
==============

NeXDaTaS can write the NeXus file of a scan in several ways.  In all of
them the components and datasources selected with the
`Component Selector <https://nexdatas.github.io/nxselector>`__ and the
`Selector Server <https://nexdatas.github.io/nxsrecselector>`__ give the XML
configuration of the file.  The setups differ in which program runs the
datasources, how the scan data travels and which program writes the file.

The diagrams show one scan from left to right: before the scan, at the
scan start, at every scan point and at the scan end.  Every row is one
program; numbered boxes are steps of the scan, lettered boxes are steps of
the program which writes the file.  Click on a diagram to open it in full
size.

.. list-table:: Overview of the setups
   :header-rows: 1
   :widths: 22 20 20 20 18

   * - Setup
     - Datasources run in
     - STEP data travels
     - File written by
     - Status
   * - :ref:`Sardana with the XML configuration <workflow-sardana-xml>`
     - NXSDataWriter
     - JSON record per point
     - NXSDataWriter
     - in production
   * - :ref:`Sardana with blissdata, without h5map <workflow-sardana-redis>`
     - NXSDataWriter (redis writer)
     - blissdata streams
     - NXSBlissWriter
     - not tested end to end
   * - :ref:`Sardana with blissdata and the nxs h5map <workflow-sardana-h5map>`
     - Sardana NXS recorder, in memory
     - blissdata streams
     - NXSBlissWriter
     - in development
   * - :ref:`BLISS with nxsrecselector profiles <workflow-bliss>`
     - BLISS session (NXSScanMeta)
     - blissdata streams
     - blisswriter or NXSBlissWriter
     - in development
   * - :ref:`Without a scan control system <workflow-null>`
     - NXSDataWriter
     - JSON record per point
     - NXSDataWriter
     - example tested

The scripts drawing the diagrams are in ``doc/files/workflows`` of the
`nexdatas.github.io <https://github.com/nexdatas/nexdatas.github.io>`__
repository; ``render.sh`` regenerates the SVG files.

.. _workflow-sardana-xml:

Sardana with the XML configuration
----------------------------------

The classic setup.  The
`Sardana Recorder <https://nexdatas.github.io/sardana-nxs-filerecorder>`__
(``NXS_FileRecorder``) fetches the XML configuration at the scan start and
sends it, together with a JSON record for every scan point, to the
`Data Writer <https://nexdatas.github.io/nxsdatawriter>`__, which runs the
datasources and writes the file.

.. figure:: files/workflows/sardana-xml-config-flow.svg
   :width: 100%
   :target: _images/sardana-xml-config-flow.svg
   :alt: NeXus configuration in a Sardana scan with the XML configuration
         only

   Sardana scan written by NXSDataWriter

Use it when the file is written at the beamline without blissdata, i.e.
with any Sardana version.

Configuration:

- the ``ScanFile`` environment variable contains a file with the ``.nxs``
  extension, e.g. ``scan.nxs``, so that Sardana uses ``NXS_FileRecorder``;
- the writer is the ``WriterDevice`` of the selector profile or the first
  exported NXSDataWriter.  Without one the recorder uses an in-process
  writer configured by the ``NeXusWriterProperties`` environment variable;
- ``NeXusWriterModes``, e.g. ``NOINIT`` or ``NOSTEP``, switch off the
  datasources of a strategy.

INIT datasources run at the scan start, after the pre-scan hooks.  The
``CacheConfiguration`` property of the Selector Server speeds up the
creation of the XML configuration.

.. _workflow-sardana-redis:

Sardana with blissdata, without h5map
-------------------------------------

NXSDataWriter with the ``redis`` writer of
`nxstools <https://nexdatas.github.io/nxstools>`__ runs the datasources as
in the classic setup but writes no file.  It publishes the scan to
blissdata instead: INIT and FINAL values and the XML configuration go to
the snapshot of the scan, STEP values to one stream per field.
NXSBlissWriter creates the file structure from the XML configuration and
fills it with the snapshot values and the stream data.

.. figure:: files/workflows/sardana-xml-redis-flow.svg
   :width: 100%
   :target: _images/sardana-xml-redis-flow.svg
   :alt: NeXus configuration in a Sardana scan with blissdata and
         NXSBlissWriter, without h5map

   Sardana scan published by NXSDataWriter and written by NXSBlissWriter

Use it to provide the scan data to blissdata clients, e.g. for online
data analysis, with Sardana versions without a blissdata publisher.

Configuration:

- NXSDataWriter: the ``Writer`` property is
  ``redis?redisurl=redis://<host>:<port>&session=<session>``;
- NXSDataWriter: ``AddingLogs`` stays ``True``.  The XML configuration
  reaches blissdata as the log field of the datasource
  ``nxsdatawriter_xmlsettings``, which NXSBlissWriter needs;
- NXSBlissWriter: ``RedisUrl`` and ``Session`` of the same blissdata
  session, ``SaveRequestedScansOnly`` is ``False``.

With the ``h5redis`` writer NXSDataWriter writes the file itself as well,
so NXSBlissWriter should not write the scans of that session.

.. note::
   This setup is described from the code of nxswriter, nxstools and
   nxsblisswriter and has not been tested end to end yet.

.. _workflow-sardana-h5map:

Sardana with blissdata and the nxs h5map
----------------------------------------

The blissdata publisher of Sardana publishes the scan data.  At the scan
setup the ``nxs`` h5map builder of the Sardana Recorder builds the NeXus
tree of the XML configuration in memory, runs the INIT datasources and
exports the tree as an h5map, i.e. a JSON description of the file in the
scan info.  STEP fields refer to the blissdata streams of the channels.
NXSBlissWriter writes the file from the h5map and the streams; the
recorder writes no file.

.. figure:: files/workflows/sardana-blissdata-h5map-flow.svg
   :width: 100%
   :target: _images/sardana-blissdata-h5map-flow.svg
   :alt: NeXus configuration in a Sardana blissdata scan with the nxs h5map

   Sardana blissdata scan written by NXSBlissWriter from the nxs h5map

Use it with Sardana versions with the blissdata publisher, when the
detectors stream their data to blissdata, e.g. Lima detectors.

Configuration:

- ``senv BlissdataH5Map nxs`` and the file of the scan, either

  - ``nx_scan_file`` in ``NexusWriterOpts``, e.g. ``scans.nxs``, or
  - without ``nx_scan_file``, the NeXus file of ``ScanFile``, e.g.
    ``scan.nxs``, used only in continuous scans with
    ``senv ScanDataPublisherCreateRecords False``, i.e. without the classic
    Sardana recorders;

- sardana-nxs-recorder >= 3.42.4, whose ``nxs`` builder exports the h5map
  of the first NeXus recorder for the file of the scan;
- ``nx_save`` is ``True`` in ``NexusWriterOpts`` and the
  ``BlissdataScanSaver`` is ``blisswriter_tango``, which calls ``SaveScan``
  of the writer devices of the ``BLISSDATA_WRITER_TANGO_CLASSES`` custom
  setting, e.g. ``["NXSBlissWriter"]``;
- NXSBlissWriter: ``SaveRequestedScansOnly`` and
  ``SerialNoFromScanNumber`` are ``True``.

The file is used as it is, i.e. without the ``_<ScanID>`` suffix of the
recorder, and ``nx_single_file`` keeps all scans in it as entries
``scan_<ScanID>``.  Scans which are not saved by NXSBlissWriter, e.g. step
scans without ``nx_scan_file``, are written by the recorder itself as in
the classic setup.

If the h5map builder fails, Sardana publishes the scan without h5map and
the recorder writes the file itself as in the classic setup.  The file of
the scan is already selected at the scan creation, so NXSBlissWriter may
be asked to save the same file as well.

.. note::
   The blissdata publisher of Sardana is not released yet.

.. _workflow-bliss:

BLISS with nxsrecselector profiles
----------------------------------

In a BLISS session the profiles of the Selector Server add NeXDaTaS
metadata to BLISS scans.  ``NXSScanMeta`` of nxsrecconfig runs the INIT and
FINAL datasources in the session and adds their fields to the scan as
metadata, and an h5map hook adds the STEP fields of the profile as links
to the BLISS data.  The file is written either by the BLISS writer
(``blisswriter``) or by NXSBlissWriter.

.. figure:: files/workflows/bliss-h5map-flow.svg
   :width: 100%
   :target: _images/bliss-h5map-flow.svg
   :alt: NeXus configuration in a BLISS scan with nxsrecselector profiles

   BLISS scan with the metadata of an nxsrecselector profile

Use it at BLISS beamlines which use the components and datasources of
NeXDaTaS.

Configuration:

- in the session setup ``setup_nexdatas(links=True)`` of
  ``nxsrecconfig.BlissSession``, or ``NXSScanMeta().register(links=True)``;
- the Component Selector with the BLISS backend selects the components and
  channels of the session;
- the writer of the session: ``SCAN_SAVING.writer`` is ``"nexus"`` for
  blisswriter, or ``"external"`` with an NXSBlissWriter device of the
  session.  Only one of them writes the scans of a session.

The STEP links need BLISS 2.3.0 or newer; with older versions the STEP
fields are not linked.

.. note::
   The h5map hook API of BLISS is not released yet.  This setup has not
   been tested in a real BLISS session.

.. _workflow-null:

Without a scan control system
-----------------------------

NXSRecSelector with the ``null`` backend works without Sardana and BLISS:
the profiles, components and datasources are selected as usual, but there
are no measurement groups and no MacroServer.  A program of your own runs
the scan.  It creates the XML configuration of the current profile with
``WriterConfiguration`` of nxsrecconfig, which adds a dynamic component for
the channels of the program, and records the scan with NXSDataWriter.  The
channels of the program are CLIENT datasources, their values are sent in a
JSON record at every scan point.

.. figure:: files/workflows/null-backend-flow.svg
   :width: 100%
   :target: _images/null-backend-flow.svg
   :alt: NeXus configuration in a scan without a scan control system

   Scan of a client program recorded by NXSDataWriter

Use it for scans of programs which are not Sardana or BLISS, e.g. scripts
of a test setup or of a single detector, with the same components and
datasources as the beamline.

Configuration:

- NXSRecSelector: the ``Backend`` property is ``null``, ``ConfigDevice``
  and ``WriterDevice`` are the configuration server and the data writer;
- the profile is selected by the ``MntGrp`` attribute, e.g. in
  nxselector, and stored with ``StoreProfile``;
- the scan environment of the selector, e.g. ``ScanFile`` and ``ScanID``,
  is kept in its memory and lost when the server restarts, so the program
  sets the file name itself.

An example client, :download:`null_backend_scan.py
<files/workflows/null_backend_scan.py>`, records a scan of two channels:

.. literalinclude:: files/workflows/null_backend_scan.py
   :language: python
   :lines: 20-

Instead of a Python program the ``nxsdata`` command of nxstools can send
the commands of NXSDataWriter, e.g. from a shell script.  With the
``redis`` writer, NXSDataWriter publishes the scan to blissdata and
NXSBlissWriter writes the file, as in
:ref:`Sardana with blissdata, without h5map <workflow-sardana-redis>`.
