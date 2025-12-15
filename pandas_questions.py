"""Plotting referendum results in pandas.

In short, we want to make beautiful map to report results of a referendum. In
some way, we would like to depict results with something similar to the maps
that you can find here:
https://github.com/x-datascience-datacamp/datacamp-assignment-pandas/blob/main/example_map.png

To do that, you will load the data as pandas.DataFrame, merge the info and
aggregate them by regions and finally plot them on a map using `geopandas`.
"""
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt


def load_data():
    """Load data from the CSV files referundum/regions/departments."""
    referendum = pd.read_csv('data/referendum.csv', sep=';')
    regions = pd.read_csv('data/regions.csv')
    departments = pd.read_csv('data/departments.csv')

    return referendum, regions, departments


def merge_regions_and_departments(
    regions: pd.DataFrame,
    departments: pd.DataFrame
) -> pd.DataFrame:
    """Merge regions and departments in one DataFrame.

    The columns in the final DataFrame should be:
    ['code_reg', 'name_reg', 'code_dep', 'name_dep']
    """
    regions_renamed = regions.rename(columns={
        'code': 'code_reg',
        'name': 'name_reg',
    })
    departments_renamed = departments.rename(columns={
        'code': 'code_dep',
        'name': 'name_dep',
    })

    merged = departments_renamed.merge(
        regions_renamed[['code_reg', 'name_reg']],
        left_on='region_code',
        right_on='code_reg',
        how='left'
    )

    return merged[['code_reg', 'name_reg', 'code_dep', 'name_dep']]


def merge_referendum_and_areas(
    referendum: pd.DataFrame,
    regions_and_departments: pd.DataFrame
) -> pd.DataFrame:
    """Merge referendum and regions_and_departments in one DataFrame.

    You can drop the lines relative to DOM-TOM-COM departments, and the
    french living abroad, which all have a code that contains `Z`.

    DOM-TOM-COM departments are departements that are remote from metropolitan
    France, like Guadaloupe, Reunion, or Tahiti.
    """
    ref_clean = referendum.copy()
    ref_clean['code_dep'] = ref_clean['Department code'].astype(str)
    ref_clean['code_dep'] = ref_clean['code_dep'].str.zfill(2)
    ref_clean = ref_clean[~ref_clean['code_dep'].str.contains('Z')]
    ref_clean['Department code'] = ref_clean['code_dep']

    merged = ref_clean.merge(
        regions_and_departments,
        on='code_dep',
        how='left'
    )

    return merged[[
        'Department code', 'Department name', 'Town code', 'Town name',
        'Registered', 'Abstentions', 'Null', 'Choice A', 'Choice B',
        'code_dep', 'code_reg', 'name_reg', 'name_dep'
    ]]


def compute_referendum_result_by_regions(
    referendum_and_areas: pd.DataFrame
) -> pd.DataFrame:
    """Return a table with the absolute count for each region.

    The return DataFrame should be indexed by `code_reg` and have columns:
    ['name_reg', 'Registered', 'Abstentions', 'Null', 'Choice A', 'Choice B']
    """
    grouped = referendum_and_areas.groupby('code_reg').agg({
        'name_reg': 'first',
        'Registered': 'sum',
        'Abstentions': 'sum',
        'Null': 'sum',
        'Choice A': 'sum',
        'Choice B': 'sum'
    })

    return grouped


def plot_referendum_map(
    referendum_result_by_regions: pd.DataFrame
) -> gpd.GeoDataFrame:
    """Plot a map with the results from the referendum.

    * Load the geographic data with geopandas from `regions.geojson`.
    * Merge these info into `referendum_result_by_regions`.
    * Use the method `GeoDataFrame.plot` to display the result map. The results
      should display the rate of 'Choice A' over all expressed ballots.
    * Return a gpd.GeoDataFrame with a column 'ratio' containing the results.
    """
    geo_regions = gpd.read_file('data/regions.geojson')
    referendum_reset = referendum_result_by_regions.reset_index()

    merged = geo_regions.merge(
        referendum_reset,
        left_on='code',
        right_on='code_reg'
    )

    merged['ratio'] = 1 - (
        merged['Choice B'] /
        (merged['Choice A'] + merged['Choice B'])
    )
    merged.plot(column='ratio', legend=True)

    return merged


if __name__ == "__main__":

    referendum, df_reg, df_dep = load_data()
    regions_and_departments = merge_regions_and_departments(
        df_reg, df_dep
    )
    referendum_and_areas = merge_referendum_and_areas(
        referendum, regions_and_departments
    )
    referendum_results = compute_referendum_result_by_regions(
        referendum_and_areas
    )
    print(referendum_results)

    plot_referendum_map(referendum_results)
    plt.show()
