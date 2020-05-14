from pyproj import CRS, Transformer


class SwitzerlandLv95Projection:
    """
    Projection from the Swiss authority-official coordinate system, to polar coordinates.
    """
    __projection_for_Switzerland_LV95: CRS
    __transformer: Transformer

    def __init__(self):
        self.__projection_for_Switzerland_LV95 = CRS.from_wkt(
            # taken from https://epsg.io/2056
            """
                PROJCS["CH1903+ / LV95",
                    GEOGCS["CH1903+",
                        DATUM["CH1903+",
                            SPHEROID["Bessel 1841",6377397.155,299.1528128],
                            TOWGS84[674.374,15.056,405.346,0,0,0,0]],
                        PRIMEM["Greenwich",0,
                            AUTHORITY["EPSG","8901"]],
                        UNIT["degree",0.0174532925199433,
                            AUTHORITY["EPSG","9122"]],
                        AUTHORITY["EPSG","4150"]],
                    PROJECTION["Hotine_Oblique_Mercator_Azimuth_Center"],
                    PARAMETER["latitude_of_center",46.9524055555556],
                    PARAMETER["longitude_of_center",7.43958333333333],
                    PARAMETER["azimuth",90],
                    PARAMETER["rectified_grid_angle",90],
                    PARAMETER["scale_factor",1],
                    PARAMETER["false_easting",2600000],
                    PARAMETER["false_northing",1200000],
                    UNIT["metre",1,
                        AUTHORITY["EPSG","9001"]],
                    AXIS["Easting",EAST],
                    AXIS["Northing",NORTH],
                    AUTHORITY["EPSG","2056"]]
            """.replace(" ", "").replace("\n", "")
        )
        self.__transformer = Transformer.from_crs(self.__projection_for_Switzerland_LV95, "EPSG:4326")

    def project_to_latlon(self, easting, northing):
        return self.__transformer.transform(easting, northing)
