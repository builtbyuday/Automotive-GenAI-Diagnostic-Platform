import unittest
from app.config import VEHICLES_DIR, DTC_DIR, CAN_DIR, UDS_DIR
from app.schemas.vehicle import Vehicle
from app.schemas.diagnostic import CANFrame
from app.automotive.dtc_catalog import load_dtc_catalog, find_dtc
from app.automotive.can_log import load_can_csv, decode_obd_pid
from app.automotive.uds_session import load_uds_session, pair_request_response

class Sprint1Tests(unittest.TestCase):
    def test_vehicle_samples_include_ice_and_ev(self):
        import json
        vehicles = json.loads((VEHICLES_DIR / "vehicle_master.json").read_text())
        assert {v["powertrain"] for v in vehicles} == {"ICE", "EV"}

    def test_rejects_invalid_ev_fuel_type(self):
        with self.assertRaises(ValueError):
            Vehicle(vehicle_id="BAD_EV", powertrain="EV", fuel_type="Petrol",
                    model_year=2025, ecus=[{"ecu_id":"BMS","name":"Battery","role":"Monitor"}])

    def test_dtc_catalog_filters_by_powertrain(self):
        records = load_dtc_catalog(DTC_DIR / "dtc_master.csv")
        assert len(find_dtc(records, "P0301", "ICE")) == 1
        assert len(find_dtc(records, "P0301", "EV")) == 0
        assert len(find_dtc(records, "P0562", "EV")) == 1

    def test_can_parser_decodes_supported_obd_pids(self):
        frames = load_can_csv(CAN_DIR / "ice_obd_sample.csv")
        decoded = [decode_obd_pid(frame) for frame in frames]
        assert decoded[0]["value"] == 1726
        assert decoded[1]["value"] == 40
        assert decoded[2]["value"] == 83

    def test_can_payload_dlc_validation(self):
        frame = CANFrame(timestamp=0.1, can_id=0x123, dlc=2, data="AA")
        with self.assertRaises(ValueError):
            frame.validate_payload()

    def test_uds_request_response_pairs(self):
        messages = load_uds_session(UDS_DIR / "uds_session.json")
        pairs = pair_request_response(messages)
        assert len(pairs) == 2
        assert pairs[0][0].service_id == "0x19"
        assert pairs[0][1].service_id == "0x59"

    def test_ecu_configuration(self):
        import json
        master = json.loads((VEHICLES_DIR / "vehicle_master.json").read_text())
        config = json.loads((VEHICLES_DIR / "ecu_configuration.json").read_text())
        self.assertEqual(config, {v["vehicle_id"]: v["ecus"] for v in master})
        for vehicle in master:
            model = Vehicle(**vehicle)
            expected = {"ICE": "ECM", "EV": "BMS"}[model.powertrain]
            self.assertIn(expected, [ecu.ecu_id for ecu in model.ecus])

    def test_ev_can(self):
        frames = load_can_csv(CAN_DIR / "ev_sample.csv")
        self.assertEqual([f.can_id for f in frames], [0x701, 0x702])
        self.assertEqual([f.dlc for f in frames], [8, 8])
