Project goals
=============

The aim of the project is to store the data of synchrotron (and neutron)
beamline experiments in `NeXus <https://www.nexusformat.org>`__ files
without putting the NeXus logic into the beamline control software. The
structure of the files and the origin of every stored value are described
by XML configurations, while dedicated servers take care of the
configurations and of the data IO.

How it works
------------

.. figure:: files/overview.svg
   :alt: You start a scan in the control software, which controls the
         beamline devices and tells the NeXus writer about every scan step.
         The writer collects the measured values and writes them into
         a NeXus file, laid out as given by the configuration.
   :width: 100%
   :align: center

#. **You** start a scan, e.g. ``ascan`` in Sardana or BLISS.
#. **The control software** moves the motors, counts and triggers the
   detectors, and tells the NeXus writer when the scan starts, at every
   scan step and when it ends.
#. **The configuration** tells the writer which data to store, where in the
   file and from which devices or databases to read them.
#. **The NeXus writer** collects the measured values and writes them, with
   the metadata of the experiment, into the **NeXus file**.
#. Large detector images are written by the detectors themselves and linked
   into the NeXus file.

Goals
-----

* **Data IO separated from the control client.** The client only tells the
  writer when to open a file or an entry and when a scan point is recorded,
  and passes its own data as JSON. The whole NeXus logic is kept in the
  writer.

* **Configuration by XML.** Files are described by the tags of the
  `NXDL standard <https://manual.nexusformat.org/nxdl.html>`__, extended by
  tags for data sources, compression and virtual datasets, see
  :doc:`design`.

* **Reusable components.** Parts of the configuration, e.g. a detector or
  a monochromator, are prepared once as components with their datasources
  (by the Component Designer or the command-line tools) and stored in the
  Configuration Server. For every experiment the required components are
  selected (by the Component Selector and the Selector Server) and merged
  into one configuration.

* **Data read without client interaction** from

  * Tango servers -- attributes, commands and properties,
  * SQL databases -- MySQL, PostgreSQL and Oracle,
  * client JSON records, e.g. the scan data of Sardana,
  * python scripts evaluating other datasources (PYEVAL),
  * datasources of external python packages registered via JSON.

* **Data stored at the right time** given by their strategies, i.e. when
  an entry is opened (*INIT*), at every scan point (*STEP*), when the entry
  is closed (*FINAL*) or by a post-processing program (*POSTRUN*).

* **Robust acquisition.** Datasources marked by *canfail* do not stop the
  measurement when they cannot be read. The writer has synchronous and
  asynchronous commands.

* **High data rates.** Detectors write their data into their own files,
  which are linked into the NeXus file by external links or virtual
  datasets.

* **Several control systems.** Sardana scans are recorded by the NeXus
  recorder and the Data Writer. *Blissdata scans*, i.e. scans published to
  blissdata by BLISS or by the blissdata publisher of Sardana, are written
  by NXSBlissWriter. Both use the same component configurations.
  FIOBlissWriter writes blissdata scans also as FIO files, i.e. simple text
  files.

* **Files written from blissdata.** For blissdata scans the NeXus file can
  also be described by *h5maps*, i.e. JSON descriptions of the file tree
  referring to the data streams of the scan. The Data Writer exports the
  configured tree to h5maps, and blisswriter or NXSBlissWriter writes the
  file, see :doc:`diagrams`.

* **Several file backends.** The Data Writer writes HDF5 files with h5py or
  h5cpp (python-pninexus); h5redis additionally publishes the data to
  blissdata.

.. figure:: files/components.svg
   :alt: Components such as a detector, a monochromator, a sample or the
         default component are prepared once. You select the ones for your
         experiment and they are merged into one file layout.
   :width: 100%
   :align: center

   Components are prepared once by the beamline staff. For every
   experiment you only select the required ones.

Components
----------

* **Data Writer** (NXSDataWriter) -- Tango server writing NeXus files
* **Configuration Server** (NXSConfigServer) -- Tango server storing
  components and datasources in a MySQL database
* **Selector Server** (NXSRecSelector) -- Tango server selecting components
  and creating the configuration for a scan
* **Component Designer** and **Component Selector** (nxselector) -- GUIs
  for creating and selecting components
* **Sardana recorder** (sardana-nxs-recorder) -- NeXus recorder of Sardana
  scans
* **NXSBlissWriter** -- writer of NeXus files from blissdata scans,
  published by BLISS or Sardana
* **FIOBlissWriter** -- writer of FIO text files from blissdata scans
* **Command-line tools** (nxstools) -- creating components and datasources,
  configuring the servers, collecting and converting files

How they work together is shown in :doc:`diagrams`.

The importance of the client
============================

All operations carried out on a beamline are orchestrated by the control
client (CC), the software operated by the beamline scientists and the
users, e.g. a Sardana MacroServer with its macros or a BLISS session.
Although the term client suggests that it is only a minor component aside
from all the hardware control servers, databases and other software running
on a beamline, it is responsible for all the other components and tells
them what to do at which point in time. In terms of an orchestra, the CC is
the conductor which tells each group of instruments or individual artist
what to do at a certain point in time.

It is important to understand the role of the CC in the entire software
system of a beamline as it determines who is responsible for certain
operations. Historically, it was the job of the CC to write the data
recorded during the experiment. With complex data formats like NeXus, the IO
code becomes complex, and every control client would have to implement it.
Therefore, NeXDaTaS takes over this job: the CC only selects the
configuration, sends commands and its own data, while the Data Writer, or
NXSBlissWriter for blissdata scans, reads the other data by itself and
writes the NeXus files.

A detailed overview of the servers and programs is given in
:doc:`diagrams`.

.. rubric:: Picture credits

The icons are from `Font Awesome Free <https://fontawesome.com>`__,
licensed under `CC BY 4.0 <https://creativecommons.org/licenses/by/4.0/>`__.
