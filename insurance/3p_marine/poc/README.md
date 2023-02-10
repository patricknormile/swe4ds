# Third Party Data POC
### 2022-11-28

## Contributors

Stakeholders:  Gavin Spencer, Mike Cantrell, Alex Haar

Data Scientist: Alex McDougal

## Project Scope

<b>Deliverables</b>
- Identify third party data category to pursue
- Initiate conversations with vendors
- Create POC using sample data from vendors
- Select & purchase data

<a href="https://docs.google.com/document/d/1MihtcjTvFnJLKqGbwVBzTK742EgyppjCqaNc0ooNblw/edit?usp=sharing">Scope Document</a>

<a href="https://drive.google.com/drive/folders/127pxBiyY-GyGSBnU7upj-DSLwLx4ufK9?usp=share_link">Drive Folder</a>

## Input Data
### IHS Markit
Samples for the first 2 weeks of 2022
- Historical_Movements_LA_Imports_from_Chile_Jan_2022.xlsx: very small sample of port calls. Not useful
- MovementData_1_14_Nov.CSV: Port, anchorage, and transit calls
- 202211230502_BerthCalls_01_14_Nov.CSV: Berth calls
- CHData_01_14_Nov.txt: AIS data
- PIERS_US_BOL_Imports_HS_08_01_01_2022.csv: Bills of lading sample
- PortPERF_Sample1.xlsb: Port performances metrics per port per month. Includes crane activity times, time spent in customs, etc.

### MarineTraffic
Port & berth calls are for the first 2 weeks of 2022 at the port of Long Beach.
- Parsyl_Port_Call_USLGB.txt: Port calls
- Parsyl_Berth_Call_USLGB.txt: Berth calls
- SAL_4013_data.csv: AIS data for the vessel SEA FALCON
- Parsyl_Route_between_Valparaiso_and_LGB.txt: Route between Valparaiso, Chile and Long Beach. Calculated based on average movements of ships between these two ports.

## Model
EDA for both vendors and the above input datasets here:

01-marinetraffic

02-ihsmarkit

## Outputs
<a href="https://docs.google.com/document/d/1clUBFBL-eWLWKSyzNBw8Zbs_Kj7s8h5Qey5Pp98gMuQ/edit?usp=sharing">Conclusions Writeup</a>

TODO: Add in sample presentation

