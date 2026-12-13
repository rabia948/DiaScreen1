"""STEP 3 - Visualize the data (exploratory data analysis)
Charts that show the class balance, the missing values, how each feature differs between
people with and without diabetes, and how strongly each feature is linked to diabetes.
Output: reports/figures/eda/*.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

import _setup
from src import config
from src.data_prep import load_clean, load_raw

_setup.banner(3, "Visualize the data")
sns.set_theme(style="whitegrid")
COLORS = {0: "#16A34A", 1: "#DC2626"}
out = config.EDA_FIG_DIR
out.mkdir(parents=True, exist_ok=True)
df = load_clean()
raw = load_raw()
label = df[config.TARGET].map({0: "No diabetes", 1: "Diabetes"})


def save(name):
    plt.tight_layout()
    plt.savefig(out / name, dpi=130)
    plt.close()
    print(f"Saved: {(out / name).relative_to(config.ROOT)}")


# 1. Class balance
plt.figure(figsize=(5, 4))
ax = sns.countplot(x=label, hue=label, palette=["#16A34A", "#DC2626"], legend=False)
for p in ax.patches:
    ax.annotate(f"{int(p.get_height())}", (p.get_x() + p.get_width() / 2, p.get_height()),
                ha="center", va="bottom")
plt.title("Class balance"); plt.xlabel(""); plt.ylabel("People")
save("1_class_balance.png")

# 2. Missing values (impossible zeros)
miss = (raw[config.ZERO_MEANS_MISSING] == 0).sum().sort_values()
plt.figure(figsize=(6, 4))
miss.plot(kind="barh", color="#D97706")
plt.title("Values not recorded (stored as 0)"); plt.xlabel("Rows")
save("2_missing_values.png")

# 3. Distributions by outcome
fig, axes = plt.subplots(2, 4, figsize=(14, 6.5))
for ax, col in zip(axes.ravel(), config.FEATURES_DETAILED):
    sns.histplot(data=df, x=col, hue=label, bins=25, ax=ax, element="step",
                 palette={"No diabetes": "#16A34A", "Diabetes": "#DC2626"})
    ax.set_title(config.NICE_NAMES[col]); ax.set_xlabel("")
    if ax is not axes[0, 0]:
        ax.get_legend().remove()
fig.suptitle("Feature distributions by outcome", fontsize=14)
save("3_distributions.png")

# 4. Correlation heatmap
plt.figure(figsize=(8, 6.5))
sns.heatmap(df.corr(), annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, square=True)
plt.title("Correlation between features (after cleaning)")
save("4_correlation_heatmap.png")

# 5. Link with diabetes
link = df.corr()[config.TARGET].drop(config.TARGET).sort_values()
plt.figure(figsize=(6, 4.5))
link.rename(config.NICE_NAMES).plot(kind="barh", color="#0F6CBD")
plt.title("Correlation with diabetes"); plt.xlabel("Pearson r")
save("5_correlation_with_outcome.png")
print(f"\nStrongest link with diabetes: {link.index[-1]} (r = {link.iloc[-1]:.2f})")
