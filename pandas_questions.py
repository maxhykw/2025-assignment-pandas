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


def merge_regions_and_departments(regions, departments):
    """Merge regions and departments in one DataFrame.

    The columns in the final DataFrame should be:
    ['code_reg', 'name_reg', 'code_dep', 'name_dep']
    """
    # Rename columns (to match the desired output)
    regions = regions.rename(columns={'code': 'code_reg', 'name': 'name_reg'})
    departments = departments.rename(
        columns={'code': 'code_dep', 'name': 'name_dep'}
    )

    # Merge on region code
    merged = pd.merge(
        departments,
        regions,
        left_on='region_code',
        right_on='code_reg'
    )

    return merged[['code_reg', 'name_reg', 'code_dep', 'name_dep']]


def merge_referendum_and_areas(referendum, regions_and_departments):
    """Merge referendum and regions_and_departments in one DataFrame.

    You can drop the lines relative to DOM-TOM-COM departments, and the
    french living abroad, which all have a code that contains `Z`.

    DOM-TOM-COM departments are departements that are remote from metropolitan
    France, like Guadaloupe, Reunion, or Tahiti.
    """
    referendum = referendum.copy()

    # Ensure department code is string for filtering and matching
    referendum['Department code'] = referendum['Department code'].astype(str)

    # Drop lines where department code contains "Z"
    referendum = referendum[~referendum['Department code'].str.contains('Z')]

    # Normalize department codes to be 2 digits (ex: "1" -> "01")
    # to match the format in regions_and_departments
    referendum['code_dep'] = referendum['Department code'].str.zfill(2)

    # Merge with regions and departments
    merged = pd.merge(
        referendum,
        regions_and_departments,
        on='code_dep'
    )

    return merged


def compute_referendum_result_by_regions(referendum_and_areas):
    """Return a table with the absolute count for each region.

    The return DataFrame should be indexed by `code_reg` and have columns:
    ['name_reg', 'Registered', 'Abstentions', 'Null', 'Choice A', 'Choice B']
    """
    # Group by region code and name, summing the numeric columns
    grouped = referendum_and_areas.groupby(['code_reg', 'name_reg'])[
        ['Registered', 'Abstentions', 'Null', 'Choice A', 'Choice B']
    ].sum()

    # Reset index to move code_reg and name_reg back to columns
    # then set code_reg as the index
    grouped = grouped.reset_index()
    grouped = grouped.set_index('code_reg')

    return grouped


def plot_referendum_map(referendum_result_by_regions):
    """Plot a map with the results from the referendum.

    * Load the geographic data with geopandas from `regions.geojson`.
    * Merge these info into `referendum_result_by_regions`.
    * Use the method `GeoDataFrame.plot` to display the result map. The results
      should display the rate of 'Choice A' over all expressed ballots.
    * Return a gpd.GeoDataFrame with a column 'ratio' containing the results.
    """
    regions_geo = gpd.read_file('data/regions.geojson')

    # Merge the geographic data with the referendum results
    # We use 'nom' from the geojson and 'name_reg' from our results
    merged = regions_geo.merge(
        referendum_result_by_regions,
        left_on='nom',
        right_on='name_reg'
    )

    # Calculate the ratio of Choice A over expressed
    # ballots (Choice A + Choice B)
    merged['ratio'] = merged['Choice A'] / (
        merged['Choice A'] + merged['Choice B']
    )

    # Plot the map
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
