Project goals
=============

The aim of the project is to store the data of synchrotron (and neutron)
beamline experiments in `NeXus <https://www.nexusformat.org>`__ files
without putting the NeXus logic into the beamline control software. The
structure of the files and the origin of every stored value are described
by XML configurations, while dedicated servers take care of the
configurations and of the data IO.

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
  recorder and the Data Writer, BLISS scans by nxsblisswriter, both with the
  same component configurations.

* **Several file backends.** The Data Writer writes HDF5 files with h5py or
  h5cpp (python-pninexus); h5redis additionally publishes the data to
  blissdata.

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
* **nxsblisswriter** -- writer of NeXus files from BLISS scans via
  blissdata
* **Command-line tools** (nxstools) -- creating components and datasources,
  configuring the servers, collecting and converting files

How they work together is shown in :doc:`diagrams`.

The importance of the client
============================

.. mermaid::

   flowchart TB
       User(["User / beamline staff"])
       GUI["nxselector<br/>Component Selector"]
       Sel["NXSRecSelector<br/>Selector Server"]
       CS["NXSConfigServer<br/>Configuration Server"]
       CDB[("MySQL: components<br/>and datasources")]
       Sardana["Sardana<br/>with NeXus recorder"]
       BLISS["BLISS session"]
       W["NXSDataWriter<br/>Data Writer"]
       BW["nxsblisswriter"]
       HW["Hardware servers<br/>Tango / Sardana / EPICS"]
       DB[("Databases")]
       Exp["Experiment hardware<br/>and detectors"]
       Storage[("NeXus files")]

       User --> GUI
       User --> Sardana
       User --> BLISS
       GUI --> Sel
       Sel <--> CS
       CS <--> CDB
       Sel -- "XML configuration" --> Sardana
       Sel -- "XML configuration" --> BLISS
       Sardana -- "commands,<br/>client data" --> W
       BLISS -- "scan data via<br/>blissdata" --> BW
       Sardana -- "control" --> HW
       BLISS -- "control" --> HW
       HW --> Exp
       W -- "reads" --> HW
       W --> DB
       W --> Storage
       BW --> Storage
       Exp -- "detector files,<br/>linked" --> Storage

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
nxsblisswriter for BLISS, reads the other data by itself and writes the
NeXus files.
