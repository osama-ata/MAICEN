# -*- coding: utf-8 -*-
"""Executed automatically on Revit Application Startup."""
from pyrevit import script

logger = script.get_logger()

try:
    logger.info("BIM Data Extractor Extension successfully initialized.")
except Exception as err:
    logger.error("Initialization failure: {}".format(err))
