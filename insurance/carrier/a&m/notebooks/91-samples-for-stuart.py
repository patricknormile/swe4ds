# Databricks notebook source
# MAGIC %sql
# MAGIC select
# MAGIC   *
# MAGIC from
# MAGIC   prod_silver.carrier_shipments
# MAGIC where
# MAGIC   model in ('X4 7500 ADE')

# COMMAND ----------

# MAGIC %sql
# MAGIC select distinct model from   prod_silver.carrier_shipments

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from
# MAGIC (
# MAGIC select
# MAGIC   a.ReadID, A.AssetName, A.AssetID, A.CompanyID, A.EventType, A.EventDateTimeUTC,
# MAGIC   a.TRUSerialNumber, a.TRUModelNumber, a.DeviceID, a.DeviceFirmwareVersion,
# MAGIC   a.TruControlSystemType, a.PowerStatus, a.PowerSource, a.ControlMode,
# MAGIC   a.Comp1OperatingMode, a.Comp2OperatingMode, a.Comp3OperatingMode, a.DoorOpen,
# MAGIC   a.RemoteSwitch1Open, a.RemoteSwitch2Open, a.SwitchOnHours, a.EngineRunHours,
# MAGIC   a.StandbyHours, a.DeviceBatteryVoltage, a.EngineSpeed, a.AmbientTemp, a.SetpointTemp1,
# MAGIC   a.SetpointTemp2, a.SetpointTemp3, a.ReturnAirTemp1, a.ReturnAirTemp2, a.ReturnAirTemp3,
# MAGIC   a.SupplyAirTemp1, a.SupplyAirTemp2, a.SupplyAirTemp3, a.AlarmCodes, a.AlarmShutdown,
# MAGIC   a.FuelLevel, a.ActiveIntellisetName, a.CommunicationMode, a.TruSoftwareVersion,
# MAGIC   a.BatteryVoltage, a.PowerControlMode, a.Latitude, a.Longitude,
# MAGIC   b.model,
# MAGIC   row_number() over(partition by a.seg_id order by a.EventDateTimeUTC) as rn
# MAGIC from
# MAGIC   prod_bronze.carrier_raw_ts a
# MAGIC   inner join prod_bronze.carrier_model_info b on a.TRUModelNumber = b.index
# MAGIC where
# MAGIC   a.seg_id in ('205321S_sh_11','18101_sh_29','1948105HR_sh_0','18099_sh_4')
# MAGIC )
# MAGIC where rn <= 20
