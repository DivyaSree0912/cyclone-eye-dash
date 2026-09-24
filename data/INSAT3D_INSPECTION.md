# INSAT-3D HDF5 Inspection Report

**File:** `data\raw\insat3d\amphan\3DIMG_15MAY2020_0600_L1C_ASIA_MER_V01R00.h5`

## Root Attributes

- **Acquisition_Date**: `15MAY2020`
- **Acquisition_End_Time**: `15-MAY-2020T06:26:56`
- **Acquisition_Start_Time**: `15-MAY-2020T06:00:06`
- **Acquisition_Time_in_GMT**: `0600`
- **Datum**: `WGS84`
- **Ellipsoid**: `WGS84`
- **Ground_Station**: `BES,SAC/ISRO,Ahmedabad,INDIA.`
- **HDF_Product_File_Name**: `3DIMG_15MAY2020_0600_L1C_ASIA_MER.h5`
- **Nominal_Altitude(km)**: `[36000.0]`
- **Nominal_Central_Point_Coordinates(degrees)_Latitude_Longitude**: `[0.0, 82.0]`
- **Output_Format**: `hdf5-1.8.8`
- **Processing_Level**: `L1C`
- **Product_Creation_Time**: `2020-05-15T12:06:46`
- **Product_Type**: `SECTOR`
- **Satellite_Name**: `INSAT-3D`
- **Sensor_Id**: `IMG`
- **Sensor_Name**: `IMAGER`
- **Software_Version**: `1.0`
- **Station_Id**: `BES`
- **Unique_Id**: `3DIMG_15MAY2020_0600_ASIA_MER`
- **conventions**: `CF-1.6`
- **institute**: `BES,SAC/ISRO,Ahmedabad,INDIA.`
- **left_longitude**: `[44.5]`
- **lower_latitude**: `[-10.0]`
- **right_longitude**: `[105.5]`
- **source**: `BES,SAC/ISRO,Ahmedabad,INDIA.`
- **title**: `3DIMG_15MAY2020_0600_ASIA_MER_L1C`
- **upper_latitude**: `[45.5]`

## Datasets

### `GreyCount`
- **Full path**: `/GreyCount`
- **Shape**: `(1024,)`
- **Dtype**: `int32`
- **Elements**: `1024`
- **Fill value**: `np.int32(0)`
- **Min** (slice): `0.0`
- **Max** (slice): `1023.0`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `CLASS`: `DIMENSION_SCALE`
  - `REFERENCE_LIST`: `array shape=(11,) dtype={'names': ['dataset', 'dimension'], 'formats': ['O', '<i4'], 'offsets': [0, 8], 'itemsize': 16}`

### `IMG_MIR`
- **Full path**: `/IMG_MIR`
- **Shape**: `(1, 1616, 1618)`
- **Dtype**: `uint16`
- **Elements**: `2614688`
- **Chunks**: `(1, 324, 1618)`
- **Compression**: `gzip`
- **Fill value**: `np.uint16(35552)`
- **Min** (slice): `520.0`
- **Max** (slice): `975.0`
- **NaN/Inf count** (slice): `0`
- **Stats source**: slice (first row only)
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[1023]`
  - `bandwidth`: `[0.20000000298023224]`
  - `bits_per_pixel`: `[10]`
  - `central_wavelength`: `[3.931299924850464]`
  - `grid_mapping`: `Projection_Information`
  - `invert`: `true`
  - `lab_radiance_add_offset`: `[-0.004185390193015337]`
  - `lab_radiance_add_offset_gsics`: `[-0.01210319995880127]`
  - `lab_radiance_quad`: `[-1.31797e-07]`
  - `lab_radiance_quad_gsics`: `[-1.94106e-07]`
  - `lab_radiance_scale_factor`: `[0.00027946900809183717]`
  - `lab_radiance_scale_factor_gsics`: `[0.00041159300599247217]`
  - `long_name`: `Middle Infrared Count`
  - `radiance_units`: `mW.cm-2.sr-1.micron-1`
  - `resolution`: `[4.0]`
  - `resolution_unit`: `km`
  - `wavelength_unit`: `micron`

### `IMG_MIR_RADIANCE`
- **Full path**: `/IMG_MIR_RADIANCE`
- **Shape**: `(1024,)`
- **Dtype**: `float32`
- **Elements**: `1024`
- **Chunks**: `(1024,)`
- **Compression**: `gzip`
- **Fill value**: `np.float32(0.0)`
- **Min** (slice): `0.0`
- **Max** (slice): `0.2058189958333969`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[999.0]`
  - `invert`: `true`
  - `long_name`: `Middle Infrared Radiance`
  - `units`: `mW.cm-2.sr-1.micron-1`

### `IMG_MIR_TEMP`
- **Full path**: `/IMG_MIR_TEMP`
- **Shape**: `(1024,)`
- **Dtype**: `float32`
- **Elements**: `1024`
- **Chunks**: `(1024,)`
- **Compression**: `gzip`
- **Fill value**: `np.float32(0.0)`
- **Min** (slice): `179.81219482421875`
- **Max** (slice): `331.7721252441406`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[999.0]`
  - `invert`: `true`
  - `long_name`: `Middle Infrared Brightness Temperature`
  - `units`: `K`

### `IMG_SWIR`
- **Full path**: `/IMG_SWIR`
- **Shape**: `(1, 1616, 1618)`
- **Dtype**: `uint16`
- **Elements**: `2614688`
- **Chunks**: `(1, 324, 1618)`
- **Compression**: `gzip`
- **Fill value**: `np.uint16(35552)`
- **Min** (slice): `69.0`
- **Max** (slice): `489.0`
- **NaN/Inf count** (slice): `0`
- **Stats source**: slice (first row only)
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[0]`
  - `bandwidth`: `[0.15000000596046448]`
  - `bits_per_pixel`: `[10]`
  - `central_wavelength`: `[1.625]`
  - `grid_mapping`: `Projection_Information`
  - `invert`: `false`
  - `lab_radiance_add_offset`: `[-0.17216600477695465]`
  - `lab_radiance_add_offset_gsics`: `[-0.17216600477695465]`
  - `lab_radiance_quad`: `[0.0]`
  - `lab_radiance_quad_gsics`: `[0.0]`
  - `lab_radiance_scale_factor`: `[0.007834999822080135]`
  - `lab_radiance_scale_factor_gsics`: `[0.007834999822080135]`
  - `long_name`: `Shortwave Infrared Count`
  - `radiance_units`: `mW.cm-2.sr-1.micron-1`
  - `resolution`: `[4.0]`
  - `resolution_unit`: `km`
  - `wavelength_unit`: `micron`

### `IMG_SWIR_RADIANCE`
- **Full path**: `/IMG_SWIR_RADIANCE`
- **Shape**: `(1024,)`
- **Dtype**: `float32`
- **Elements**: `1024`
- **Chunks**: `(1024,)`
- **Compression**: `gzip`
- **Fill value**: `np.float32(0.0)`
- **Min** (slice): `0.0`
- **Max** (slice): `6.699999809265137`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[999.0]`
  - `invert`: `false`
  - `long_name`: `Shortwave Infrared Radiance`
  - `units`: `mW.cm-2.sr-1.micron-1`

### `IMG_TIR1`
- **Full path**: `/IMG_TIR1`
- **Shape**: `(1, 1616, 1618)`
- **Dtype**: `uint16`
- **Elements**: `2614688`
- **Chunks**: `(1, 324, 1618)`
- **Compression**: `gzip`
- **Fill value**: `np.uint16(0)`
- **Min** (slice): `358.0`
- **Max** (slice): `876.0`
- **NaN/Inf count** (slice): `0`
- **Stats source**: slice (first row only)
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[1023]`
  - `bandwidth`: `[1.0]`
  - `bits_per_pixel`: `[10]`
  - `central_wavelength`: `[10.828800201416016]`
  - `grid_mapping`: `Projection_Information`
  - `invert`: `true`
  - `lab_radiance_add_offset`: `[-0.021090099588036537]`
  - `lab_radiance_add_offset_gsics`: `[-0.20654499530792236]`
  - `lab_radiance_quad`: `[-3.8403e-07]`
  - `lab_radiance_quad_gsics`: `[-5.95148e-07]`
  - `lab_radiance_scale_factor`: `[0.0016049799742177129]`
  - `lab_radiance_scale_factor_gsics`: `[0.0024873099755495787]`
  - `long_name`: `Thermal Infrared1 Count`
  - `radiance_units`: `mW.cm-2.sr-1.micron-1`
  - `resolution`: `[4.0]`
  - `resolution_unit`: `km`
  - `wavelength_unit`: `micron`

### `IMG_TIR1_RADIANCE`
- **Full path**: `/IMG_TIR1_RADIANCE`
- **Shape**: `(1024,)`
- **Dtype**: `float32`
- **Elements**: `1024`
- **Chunks**: `(1024,)`
- **Compression**: `gzip`
- **Fill value**: `np.float32(1.1e-44)`
- **Min** (slice): `0.0`
- **Max** (slice): `1.715137004852295`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[999.0]`
  - `invert`: `true`
  - `long_name`: `Thermal Infrared1 Radiance`
  - `units`: `mW.cm-2.sr-1.micron-1`

### `IMG_TIR1_TEMP`
- **Full path**: `/IMG_TIR1_TEMP`
- **Shape**: `(1024,)`
- **Dtype**: `float32`
- **Elements**: `1024`
- **Chunks**: `(1024,)`
- **Compression**: `gzip`
- **Fill value**: `np.float32(0.0)`
- **Min** (slice): `180.08901977539062`
- **Max** (slice): `340.07623291015625`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[999.0]`
  - `invert`: `true`
  - `long_name`: `Thermal Infrared1 Brightness Temperature`
  - `units`: `K`

### `IMG_TIR2`
- **Full path**: `/IMG_TIR2`
- **Shape**: `(1, 1616, 1618)`
- **Dtype**: `uint16`
- **Elements**: `2614688`
- **Chunks**: `(1, 324, 1618)`
- **Compression**: `gzip`
- **Fill value**: `np.uint16(35552)`
- **Min** (slice): `357.0`
- **Max** (slice): `869.0`
- **NaN/Inf count** (slice): `0`
- **Stats source**: slice (first row only)
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[1023]`
  - `bandwidth`: `[1.0]`
  - `bits_per_pixel`: `[10]`
  - `central_wavelength`: `[11.95930004119873]`
  - `grid_mapping`: `Projection_Information`
  - `invert`: `true`
  - `lab_radiance_add_offset`: `[-0.02154410071671009]`
  - `lab_radiance_add_offset_gsics`: `[-0.15443000197410583]`
  - `lab_radiance_quad`: `[-2.6063e-07]`
  - `lab_radiance_quad_gsics`: `[-3.90577e-07]`
  - `lab_radiance_scale_factor`: `[0.0014177300035953522]`
  - `lab_radiance_scale_factor_gsics`: `[0.002124590100720525]`
  - `long_name`: `Thermal Infrared2 Count`
  - `radiance_units`: `mW.cm-2.sr-1.micron-1`
  - `resolution`: `[4.0]`
  - `resolution_unit`: `km`
  - `wavelength_unit`: `micron`

### `IMG_TIR2_RADIANCE`
- **Full path**: `/IMG_TIR2_RADIANCE`
- **Shape**: `(1024,)`
- **Dtype**: `float32`
- **Elements**: `1024`
- **Chunks**: `(1024,)`
- **Compression**: `gzip`
- **Fill value**: `np.float32(0.0)`
- **Min** (slice): `0.0`
- **Max** (slice): `1.6102780103683472`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[999.0]`
  - `invert`: `true`
  - `long_name`: `Thermal Infrared2 Radiance`
  - `units`: `mW.cm-2.sr-1.micron-1`

### `IMG_TIR2_TEMP`
- **Full path**: `/IMG_TIR2_TEMP`
- **Shape**: `(1024,)`
- **Dtype**: `float32`
- **Elements**: `1024`
- **Chunks**: `(1024,)`
- **Compression**: `gzip`
- **Fill value**: `np.float32(0.0)`
- **Min** (slice): `180.0892791748047`
- **Max** (slice): `340.0205078125`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[999.0]`
  - `invert`: `true`
  - `long_name`: `Thermal Infrared2 Brightness Temperature`
  - `units`: `K`

### `IMG_VIS`
- **Full path**: `/IMG_VIS`
- **Shape**: `(1, 1616, 1618)`
- **Dtype**: `uint16`
- **Elements**: `2614688`
- **Chunks**: `(1, 324, 1618)`
- **Compression**: `gzip`
- **Fill value**: `np.uint16(35552)`
- **Min** (slice): `64.0`
- **Max** (slice): `406.0`
- **NaN/Inf count** (slice): `0`
- **Stats source**: slice (first row only)
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[0]`
  - `bandwidth`: `[0.25]`
  - `bits_per_pixel`: `[10]`
  - `central_wavelength`: `[0.6499999761581421]`
  - `grid_mapping`: `Projection_Information`
  - `invert`: `false`
  - `lab_radiance_add_offset`: `[-1.8589099645614624]`
  - `lab_radiance_add_offset_gsics`: `[-1.8589099645614624]`
  - `lab_radiance_quad`: `[0.0]`
  - `lab_radiance_quad_gsics`: `[0.0]`
  - `lab_radiance_scale_factor`: `[0.06308569759130478]`
  - `lab_radiance_scale_factor_gsics`: `[0.06308569759130478]`
  - `long_name`: `Visible Count`
  - `radiance_units`: `mW.cm-2.sr-1.micron-1`
  - `resolution`: `[4.0]`
  - `resolution_unit`: `km`
  - `wavelength_unit`: `micron`

### `IMG_VIS_ALBEDO`
- **Full path**: `/IMG_VIS_ALBEDO`
- **Shape**: `(1024,)`
- **Dtype**: `float32`
- **Elements**: `1024`
- **Chunks**: `(1024,)`
- **Compression**: `gzip`
- **Fill value**: `np.float32(0.0)`
- **Min** (slice): `0.0`
- **Max** (slice): `99.92381286621094`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object)]`
  - `invert`: `false`
  - `long_name`: `Visible Albedo`
  - `units`: `%`

### `IMG_VIS_RADIANCE`
- **Full path**: `/IMG_VIS_RADIANCE`
- **Shape**: `(1024,)`
- **Dtype**: `float32`
- **Elements**: `1024`
- **Chunks**: `(1024,)`
- **Compression**: `gzip`
- **Fill value**: `np.float32(0.0)`
- **Min** (slice): `0.0`
- **Max** (slice): `52.400001525878906`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[999.0]`
  - `invert`: `false`
  - `long_name`: `Visible Radiance`
  - `units`: `mW.cm-2.sr-1.micron-1`

### `IMG_WV`
- **Full path**: `/IMG_WV`
- **Shape**: `(1, 1616, 1618)`
- **Dtype**: `uint16`
- **Elements**: `2614688`
- **Chunks**: `(1, 324, 1618)`
- **Compression**: `gzip`
- **Fill value**: `np.uint16(35552)`
- **Min** (slice): `820.0`
- **Max** (slice): `957.0`
- **NaN/Inf count** (slice): `0`
- **Stats source**: slice (first row only)
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[1023]`
  - `bandwidth`: `[0.6000000238418579]`
  - `bits_per_pixel`: `[10]`
  - `central_wavelength`: `[6.884099960327148]`
  - `grid_mapping`: `Projection_Information`
  - `invert`: `true`
  - `lab_radiance_add_offset`: `[-0.003860649885609746]`
  - `lab_radiance_add_offset_gsics`: `[-0.03131780028343201]`
  - `lab_radiance_quad`: `[-6.24616e-08]`
  - `lab_radiance_quad_gsics`: `[-9.07054e-08]`
  - `lab_radiance_scale_factor`: `[0.000840498018078506]`
  - `lab_radiance_scale_factor_gsics`: `[0.0012205500388517976]`
  - `long_name`: `Water Vapor Count`
  - `radiance_units`: `mW.cm-2.sr-1.micron-1`
  - `resolution`: `[4.0]`
  - `resolution_unit`: `km`
  - `wavelength_unit`: `micron`

### `IMG_WV_RADIANCE`
- **Full path**: `/IMG_WV_RADIANCE`
- **Shape**: `(1024,)`
- **Dtype**: `float32`
- **Elements**: `1024`
- **Chunks**: `(1024,)`
- **Compression**: `gzip`
- **Fill value**: `np.float32(0.0)`
- **Min** (slice): `0.0`
- **Max** (slice): `1.1223820447921753`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[999.0]`
  - `invert`: `true`
  - `long_name`: `Water Vapor Radiance`
  - `units`: `mW.cm-2.sr-1.micron-1`

### `IMG_WV_TEMP`
- **Full path**: `/IMG_WV_TEMP`
- **Shape**: `(1024,)`
- **Dtype**: `float32`
- **Elements**: `1024`
- **Chunks**: `(1024,)`
- **Compression**: `gzip`
- **Fill value**: `np.float32(0.0)`
- **Min** (slice): `179.88746643066406`
- **Max** (slice): `320.02978515625`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[999.0]`
  - `invert`: `true`
  - `long_name`: `Water Vapor Brightness Temperature`
  - `units`: `K`

### `Projection_Information`
- **Full path**: `/Projection_Information`
- **Shape**: `(1,)`
- **Dtype**: `int32`
- **Elements**: `1`
- **Chunks**: `(1,)`
- **Compression**: `gzip`
- **Fill value**: `np.int32(8)`
- **Min** (slice): `0.0`
- **Max** (slice): `0.0`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object)]`
  - `false_easting`: `[0.0]`
  - `false_northing`: `[0.0]`
  - `grid_mapping_name`: `mercator`
  - `longitude_of_projection_origin`: `[75.0]`
  - `lower_left_lat_lon(degrees)`: `[-10.0, 44.5]`
  - `lower_right_lat_lon(degrees)`: `[-10.0, 105.5]`
  - `semi_major_axis`: `[6378137.0]`
  - `semi_minor_axis`: `[6356752.3142]`
  - `standard_parallel`: `[17.75]`
  - `upper_left_lat_lon(degrees)`: `[45.5, 44.5]`
  - `upper_left_xy(meters)`: `[-3234623.003937, 5401854.420193]`
  - `upper_right_lat_lon(degrees)`: `[45.5, 105.5]`

### `Sat_Azimuth`
- **Full path**: `/Sat_Azimuth`
- **Shape**: `(1, 1616, 1618)`
- **Dtype**: `uint16`
- **Elements**: `2614688`
- **Chunks**: `(1, 324, 1618)`
- **Compression**: `gzip`
- **Fill value**: `np.uint16(35552)`
- **Min** (slice): `13274.0`
- **Max** (slice): `21116.0`
- **NaN/Inf count** (slice): `0`
- **Stats source**: slice (first row only)
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[65535]`
  - `add_offset`: `[0.0]`
  - `grid_mapping`: `Projection_Information`
  - `long_name`: `Satellite Azimuth`
  - `scale_factor`: `[0.009999999776482582]`
  - `units`: `degree`

### `Sat_Elevation`
- **Full path**: `/Sat_Elevation`
- **Shape**: `(1, 1616, 1618)`
- **Dtype**: `int16`
- **Elements**: `2614688`
- **Chunks**: `(1, 324, 1618)`
- **Compression**: `gzip`
- **Fill value**: `np.int16(-29984)`
- **Min** (slice): `2594.0`
- **Max** (slice): `3764.0`
- **NaN/Inf count** (slice): `0`
- **Stats source**: slice (first row only)
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[32767]`
  - `add_offset`: `[0.0]`
  - `grid_mapping`: `Projection_Information`
  - `long_name`: `Satellite Elevation`
  - `scale_factor`: `[0.009999999776482582]`
  - `units`: `degree`

### `Sun_Azimuth`
- **Full path**: `/Sun_Azimuth`
- **Shape**: `(1, 1616, 1618)`
- **Dtype**: `uint16`
- **Elements**: `2614688`
- **Chunks**: `(1, 324, 1618)`
- **Compression**: `gzip`
- **Fill value**: `np.uint16(35552)`
- **Min** (slice): `11588.0`
- **Max** (slice): `22078.0`
- **NaN/Inf count** (slice): `0`
- **Stats source**: slice (first row only)
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[65535]`
  - `add_offset`: `[0.0]`
  - `grid_mapping`: `Projection_Information`
  - `long_name`: `Sun Azimuth`
  - `scale_factor`: `[0.009999999776482582]`
  - `units`: `degree`

### `Sun_Elevation`
- **Full path**: `/Sun_Elevation`
- **Shape**: `(1, 1616, 1618)`
- **Dtype**: `int16`
- **Elements**: `2614688`
- **Chunks**: `(1, 324, 1618)`
- **Compression**: `gzip`
- **Fill value**: `np.int16(-29984)`
- **Min** (slice): `4801.0`
- **Max** (slice): `6343.0`
- **NaN/Inf count** (slice): `0`
- **Stats source**: slice (first row only)
- **Attributes**:
  - `DIMENSION_LIST`: `[array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object), array([<HDF5 object reference>], dtype=object)]`
  - `_FillValue`: `[32767]`
  - `add_offset`: `[0.0]`
  - `grid_mapping`: `Projection_Information`
  - `long_name`: `Sun Elevation`
  - `scale_factor`: `[0.009999999776482582]`
  - `units`: `degree`

### `X`
- **Full path**: `/X`
- **Shape**: `(1618,)`
- **Dtype**: `float64`
- **Elements**: `1618`
- **Fill value**: `np.float64(0.0)`
- **Min** (slice): `-3234623.003937`
- **Max** (slice): `3234623.003937`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `CLASS`: `DIMENSION_SCALE`
  - `REFERENCE_LIST`: `array shape=(10,) dtype={'names': ['dataset', 'dimension'], 'formats': ['O', '<i4'], 'offsets': [0, 8], 'itemsize': 16}`
  - `long_name`: `x coordinate of projection`
  - `standard_name`: `projection_x_coordinate`
  - `units`: `m`

### `Y`
- **Full path**: `/Y`
- **Shape**: `(1616,)`
- **Dtype**: `float64`
- **Elements**: `1616`
- **Fill value**: `np.float64(0.0)`
- **Min** (slice): `-1058893.6874970002`
- **Max** (slice): `5401854.420193`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `CLASS`: `DIMENSION_SCALE`
  - `REFERENCE_LIST`: `array shape=(10,) dtype={'names': ['dataset', 'dimension'], 'formats': ['O', '<i4'], 'offsets': [0, 8], 'itemsize': 16}`
  - `long_name`: `y coordinate of projection`
  - `standard_name`: `projection_y_coordinate`
  - `units`: `m`

### `proj_dim`
- **Full path**: `/proj_dim`
- **Shape**: `(1,)`
- **Dtype**: `int32`
- **Elements**: `1`
- **Fill value**: `np.int32(0)`
- **Min** (slice): `0.0`
- **Max** (slice): `0.0`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `CLASS`: `DIMENSION_SCALE`
  - `REFERENCE_LIST`: `[(<HDF5 object reference>, 0)]`

### `time`
- **Full path**: `/time`
- **Shape**: `(1,)`
- **Dtype**: `float64`
- **Elements**: `1`
- **Fill value**: `np.float64(0.0)`
- **Min** (slice): `10713960.0`
- **Max** (slice): `10713960.0`
- **NaN/Inf count** (slice): `0`
- **Attributes**:
  - `CLASS`: `DIMENSION_SCALE`
  - `REFERENCE_LIST`: `array shape=(10,) dtype={'names': ['dataset', 'dimension'], 'formats': ['O', '<i4'], 'offsets': [0, 8], 'itemsize': 16}`
  - `units`: `minutes since 2000-01-01 00:00:00`
