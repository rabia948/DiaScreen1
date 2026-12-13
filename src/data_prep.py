"""Loading, cleaning and splitting the dataset (used by the pipeline and the app)."""
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src import config


def load_raw():
    """The original Pima Indians Diabetes file, exactly as downloaded."""
    return pd.read_csv(config.RAW_DATA)


def load_clean():
    """Cleaned dataset from step 2 (invalid zeros replaced by NaN)."""
    if config.CLEAN_DATA.exists():
        return pd.read_csv(config.CLEAN_DATA)
    return replace_invalid_zeros(load_raw())


def replace_invalid_zeros(df):
    """A 0 in Glucose, BloodPressure, SkinThickness, Insulin or BMI is impossible
    for a living person - it means the value was not recorded. Mark it as missing (NaN)."""
    df = df.copy()
    for col in config.ZERO_MEANS_MISSING:
        if col in df.columns:
            df[col] = df[col].replace(0, np.nan)
    return df


def split(df):
    """Stratified 80/20 split so both parts keep the same share of diabetes cases."""
    return train_test_split(df, test_size=config.TEST_SIZE, random_state=config.RANDOM_STATE,
                            stratify=df[config.TARGET])


def load_split():
    """Train and test sets saved by step 2."""
    return pd.read_csv(config.TRAIN_DATA), pd.read_csv(config.TEST_DATA)


def make_preprocessor():
    """Fill missing values with the median, then scale every feature.
    It lives inside the model pipeline, so the median is learned from training data only."""
    return Pipeline([("imputer", SimpleImputer(strategy="median")),
                     ("scaler", StandardScaler())])
