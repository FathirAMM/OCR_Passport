import unittest
from datetime import date

import mrz_utils as m

# ICAO 9303 specimen passport (Anna Maria Eriksson, fictional country UTO).
SPECIMEN = {
    "type": "P<", "country": "UTO", "number": "L898902C3", "check_number": "6",
    "date_of_birth": "740812", "check_date_of_birth": "2",
    "expiration_date": "120415", "check_expiration_date": "9",
    "nationality": "UTO", "sex": "F", "names": "ANNA<MARIA<<<<<<<<<<<<<<<<<<<",
    "surname": "ERIKSSON", "personal_number": "ZE184226B<<<<<",
}
TODAY = date(2026, 12, 23)


class CheckDigitTest(unittest.TestCase):
    def test_specimen_check_digits(self):
        self.assertEqual(m.check_digit("L898902C3"), "6")
        self.assertEqual(m.check_digit("740812"), "2")
        self.assertEqual(m.check_digit("120415"), "9")

    def test_wrong_digit_fails(self):
        self.assertFalse(m.is_valid("L898902C3", "5"))
        self.assertFalse(m.is_valid("L898902C3", ""))


class DateTest(unittest.TestCase):
    def test_birth_in_last_century(self):
        self.assertEqual(m.parse_mrz_date("740812", "birth", TODAY), date(1974, 8, 12))

    def test_recent_birth(self):
        self.assertEqual(m.parse_mrz_date("150101", "birth", TODAY), date(2015, 1, 1))

    def test_expiry_in_future(self):
        self.assertEqual(m.parse_mrz_date("310101", "expiry", TODAY), date(2031, 1, 1))

    def test_bad_dates(self):
        self.assertIsNone(m.parse_mrz_date("991340", "birth", TODAY))
        self.assertIsNone(m.parse_mrz_date("12AB34", "birth", TODAY))


class SummaryTest(unittest.TestCase):
    def test_specimen_summary(self):
        s = m.summarize(SPECIMEN, TODAY)
        self.assertEqual(s["Given names"], "Anna Maria")
        self.assertEqual(s["Surname"], "Eriksson")
        self.assertEqual(s["Personal number (NIC)"], "ZE184226B")
        self.assertEqual(s["Date of birth"], "1974-08-12")
        self.assertEqual(s["Age"], 52)
        self.assertEqual(s["Status"], "Expired")
        self.assertEqual(s["Sex"], "Female")
        self.assertTrue(s["all_checks_pass"])

    def test_misread_is_flagged(self):
        bad = dict(SPECIMEN, number="L898902C8")
        self.assertFalse(m.summarize(bad, TODAY)["all_checks_pass"])

    def test_clean_name_drops_ocr_fillers(self):
        self.assertEqual(m.clean_name("JOHN<<PAUL<<KKKKKK"), "John Paul")


if __name__ == "__main__":
    unittest.main()
