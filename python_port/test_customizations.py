"""Fast unit tests for the offline customization catalog."""
import unittest

from python_port.customizations import customization_catalog


class CustomizationCatalogTests(unittest.TestCase):
    def test_catalog_has_35_unique_options(self):
        items = customization_catalog()
        self.assertEqual(len(items), 35)
        ids = [item["id"] for item in items]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_item_has_label_and_supported_build(self):
        for item in customization_catalog():
            self.assertTrue(item["label"])
            self.assertGreaterEqual(item["minimum_build"], 7600)
            self.assertIn(item["scope"], {"Machine", "Default user"})


if __name__ == "__main__":
    unittest.main()
