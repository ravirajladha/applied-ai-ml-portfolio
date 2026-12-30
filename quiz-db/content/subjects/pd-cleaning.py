from helpers import mcq, tf, out, fill, lesson

SUBJECT = "pd-cleaning"

TOPICS = [
    ("missing", "Missing values"),
    ("duplicates", "Duplicates and value_counts"),
    ("types", "Type conversion"),
    ("strings", "String methods (.str)"),
    ("groupby", "groupby and aggregation"),
    ("groupby-advanced", "transform vs agg vs apply, size vs count"),
    ("merge", "merge and join"),
    ("concat", "concat"),
    ("reshape", "pivot, pivot_table and melt"),
    ("binning", "Binning with cut and qcut"),
    ("datetime", "Dates, times and resampling"),
    ("ml-prep", "Preparing data for ML and performance"),
    ("windows", "Rolling, expanding and ewm windows"),
    ("ml-features", "Leak-free feature engineering (lags, windows, target encoding)"),
]

LESSONS = {
    "missing": lesson(
        "Real tables have holes: a blank age, an unknown price. You will learn to count the missing "
        "values, then drop or fill them without fooling yourself.",
        ["`NaN` (Not a Number) is the float value pandas uses to mark a missing number; `None` and "
         "an empty CSV cell are treated as missing too.",
         "`NaN` is not equal to anything, not even itself, so test with `isna()`: `df.isna().sum()` "
         "counts the missing values in each column and `df.isna().mean()` gives the fraction.",
         "`dropna()` removes every row that has any missing value; `subset=['email']` looks only at "
         "the named columns and `how='all'` drops only rows that are completely empty.",
         "`fillna(0)` replaces missing values, `fillna({'a': 0, 'b': -1})` fills per column, and "
         "`ffill()` / `bfill()` copy the previous / next known value into the gap.",
         "`sum()` and `mean()` skip `NaN` by default, and `dropna` and `fillna` return a new object, "
         "so assign the result back to keep it."],
        example="""
import pandas as pd
import numpy as np
s = pd.Series([1, np.nan, 3])
print(s.isna().sum())          # 1
print((s == np.nan).sum())     # 0: == never finds NaN
print(s.sum(), s.mean())       # 4.0 2.0
print(s.fillna(0).tolist())    # [1.0, 0.0, 3.0]
print(s.dropna().tolist())     # [1.0, 3.0]
print(s.tolist())              # [1.0, nan, 3.0] unchanged
""",
        trap="`df[df['a'] == np.nan]` is always empty, because no value equals `NaN`. Use "
             "`df[df['a'].isna()]`. Also, text such as `''` or `'n/a'` is not missing to pandas, so "
             "`isna()` does not count it."),
    "duplicates": lesson(
        "The same customer entered twice inflates every count and total. You will learn to find "
        "repeated rows, remove them, and count how often each value appears.",
        ["`df.duplicated()` returns True for a row that repeats an EARLIER row; by default the whole "
         "row, every column, must match.",
         "`df.drop_duplicates()` removes those repeats and keeps the first occurrence; `keep='last'` "
         "keeps the last one instead.",
         "`subset=['email']` compares only the named columns, so two rows with the same email count "
         "as duplicates even when their other columns differ.",
         "`s.value_counts()` counts how many times each value appears, most frequent first; "
         "`normalize=True` gives shares that add up to 1.",
         "`s.nunique()` is the number of distinct values. Both it and `value_counts()` leave out "
         "missing values unless you pass `dropna=False`."],
        example="""
import pandas as pd
df = pd.DataFrame({"email": ["a@x", "b@x", "a@x"],
                   "plan": ["free", "pro", "pro"]})
print(df.duplicated().tolist())
# [False, False, False]   no whole row repeats
print(df.duplicated(subset="email").tolist())
# [False, False, True]
print(df["plan"].value_counts().to_dict())
# {'pro': 2, 'free': 1}
print(df["plan"].nunique())    # 2
""",
        trap="`'Pune'`, `'pune'` and `'Pune '` are three different values to pandas, so they are not "
             "duplicates and `value_counts()` shows three rows. Strip spaces and fix the case "
             "before you look for duplicates."),
    "types": lesson(
        "A number stored as text cannot be added, and a date stored as text sorts in the wrong "
        "order. You will learn to turn columns into real numbers and dates, and what to do with "
        "values that refuse to convert.",
        ["Every column has a dtype (its storage type). `object` usually means text, and a numeric "
         "column loads as `object` when even one entry is not a plain number, such as `'$12'`, "
         "`'1,200'` or `'N/A'`.",
         "`s.astype(int)` converts clean values like `'42'`, but raises `ValueError` as soon as it "
         "meets one value it cannot convert.",
         "`pd.to_numeric(s, errors='coerce')` never raises on bad values: it turns each one into "
         "`NaN`, so remove symbols like `$` and `,` with `.str.replace` first.",
         "`NaN` is a float, so an integer column with one missing value becomes `float64`.",
         "`pd.to_datetime(s)` turns text into real dates (dtype `datetime64[ns]`) that you can "
         "subtract and sort; with `errors='coerce'` a bad date becomes `NaT`, the missing value "
         "for dates."],
        example="""
import pandas as pd
s = pd.Series(["42", "1,200", "n/a"])
n = pd.to_numeric(s, errors="coerce")
print(n.tolist())              # [42.0, nan, nan]
clean = s.str.replace(",", "")
n = pd.to_numeric(clean, errors="coerce")
print(n.tolist())              # [42.0, 1200.0, nan]
d = pd.Series(["2024-01-05", "oops"])
d = pd.to_datetime(d, errors="coerce")
print(d.isna().tolist())       # [False, True]
""",
        trap="pandas reads `'05/01/2024'` month first, as 1 May 2024. Indian data is usually day "
             "first, so pass `dayfirst=True` or an explicit `format='%d/%m/%Y'`, or 5 January "
             "silently becomes 1 May."),
    "strings": lesson(
        "Names, cities and emails arrive with stray spaces and mixed case. The `.str` accessor lets "
        "you clean and search a whole text column in one line.",
        ["`s.str.lower()` runs the string method `lower()` on every value and returns a new Series; "
         "nothing changes in place, so assign the result back.",
         "Calls chain: `s.str.strip().str.title()` first removes spaces at both ends, then "
         "capitalises each word.",
         "`s.str.contains('x')`, `s.str.startswith('x')` and `s.str.endswith('x')` give a True/False "
         "Series you can sum or use to filter rows.",
         "`s.str[0]` and `s.str[1:3]` slice every string, `s.str.split(' ', expand=True)` spreads "
         "the pieces into columns, and a missing value stays missing in the result.",
         "`s.str.replace(old, new)` treats `old` as plain text unless you pass `regex=True`, while "
         "`s.str.contains(pat)` treats `pat` as a regular expression by default."],
        example="""
import pandas as pd
s = pd.Series([" asha rao", "BINU DAS ", None])
c = s.str.strip().str.title()
print(c.tolist())     # ['Asha Rao', 'Binu Das', None]
print(c.str.len().tolist())        # [8.0, 8.0, nan]
print(c.str.contains("Rao").tolist())
# [True, False, None]
print(c.str.split(" ", expand=True)[1].tolist())
# ['Rao', 'Das', None]
print(c.str[:4].tolist())          # ['Asha', 'Binu', None]
""",
        trap="A space you cannot see breaks equality: `'Pune '` is not equal to `'Pune'`, so the "
             "filter `df['city'] == 'Pune'` and any merge on that column silently miss the row. "
             "Run `.str.strip()` on text columns first."),
    "groupby": lesson(
        "\"Total sales per city\" and \"average salary per department\" are the questions asked of "
        "every table. `groupby` answers them, exactly like GROUP BY in SQL.",
        ["`df.groupby('city')['sales'].sum()` splits the rows by city, sums `sales` inside each "
         "group, and combines the answers into one value per city.",
         "`df.groupby('city')` alone computes nothing; the work happens when you call an "
         "aggregation such as `sum()`, `mean()`, `max()`, `count()` or `nunique()`.",
         "Picking one column gives a Series whose index holds the group keys in sorted order; pass "
         "`as_index=False` to get the key back as a normal column, like SQL output.",
         "`.agg(['sum', 'mean'])` gives one column per function, and named aggregation "
         "`.agg(total=('sales', 'sum'))` chooses the column, the function and the output name.",
         "Grouping by a list of columns makes one group per combination, and "
         "`.filter(lambda d: len(d) > 5)` keeps the original rows of the groups that pass a test."],
        example="""
import pandas as pd
df = pd.DataFrame({"team": ["MI", "CSK", "MI", "CSK"],
                   "runs": [40, 55, 60, 25]})
tot = df.groupby("team")["runs"].sum()
print(tot.to_dict())           # {'CSK': 80, 'MI': 100}
r = df.groupby("team", as_index=False).agg(
    total=("runs", "sum"), best=("runs", "max"))
print(r.columns.tolist())      # ['team', 'total', 'best']
print(r.values.tolist())
# [['CSK', 80, 55], ['MI', 100, 60]]
""",
        trap="`df.groupby('g').sum()` on a frame that also has a text column joins the strings "
             "together (`'x'` and `'y'` become `'xy'`), and `mean()` raises `TypeError`. Select the "
             "numeric columns first or pass `numeric_only=True`."),
    "groupby-advanced": lesson(
        "Sometimes you want one row per group, and sometimes a group total written on every "
        "original row. Choosing between `agg` and `transform` decides which one you get.",
        ["`agg` reduces each group to a single row, so the result is as long as the number of "
         "groups: use it for a summary table.",
         "`transform` returns one value for every original row, in the original order, so it can be "
         "assigned straight to a new column such as each order's customer total.",
         "`size()` counts the rows in each group, like SQL COUNT(*), while `count()` counts only the "
         "non-missing values of a column, like COUNT(col).",
         "A row whose group key is `NaN` is left out of every group by default; pass "
         "`dropna=False` to `groupby` to keep it.",
         "`apply` runs any Python function on each group; it is the most flexible and the slowest, "
         "so try the built-in `agg` and `transform` functions first."],
        example="""
import pandas as pd
import numpy as np
df = pd.DataFrame({"g": ["a", "a", "b"],
                   "v": [4, np.nan, 6]})
k = df.groupby("g")["v"]
print(k.size().tolist())           # [2, 1]  rows
print(k.count().tolist())          # [1, 1]  non-missing
print(k.agg("sum").tolist())       # [4.0, 6.0]
print(k.transform("sum").tolist()) # [4.0, 4.0, 6.0]
df["share"] = df["v"] / k.transform("sum")
print(df["share"].tolist())        # [1.0, nan, 1.0]
""",
        trap="Assigning an `agg` result to a new column, `df['t'] = df.groupby('g')['v'].agg('sum')`, "
             "gives a misaligned column: the result is indexed by group key, not by row label, so "
             "here every row gets `NaN`. Use `transform`."),
    "merge": lesson(
        "Customers sit in one table and their orders in another. `merge` matches the rows of two "
        "tables on a key column, the way a SQL JOIN does.",
        ["`a.merge(b, on='id')` pairs each row of `a` with the rows of `b` that have the same `id` "
         "and puts the columns of both side by side.",
         "The default `how='inner'` keeps only keys found in both tables; `'left'` keeps every row "
         "of the left table, and `'outer'` keeps every row of both.",
         "Where a kept row has no partner, the other table's columns are filled with `NaN`, which "
         "also turns an integer column into `float64`.",
         "If the key columns have different names use `left_on=` and `right_on=`; other columns "
         "that share a name get `_x` and `_y` endings, which `suffixes=` changes.",
         "`a.join(b)` is the shortcut that matches on the index and defaults to a left join, while "
         "`merge` matches on the shared column names and defaults to inner."],
        example="""
import pandas as pd
cust = pd.DataFrame({"cid": [1, 2, 3],
                     "name": ["Asha", "Binu", "Meena"]})
orders = pd.DataFrame({"cid": [1, 1, 3, 9],
                       "amt": [250, 100, 80, 60]})
inner = cust.merge(orders, on="cid")
print(len(inner))                  # 3: cid 2 and 9 drop
left = cust.merge(orders, on="cid", how="left")
print(len(left), left["amt"].dtype)    # 4 float64
outer = cust.merge(orders, on="cid", how="outer")
print(len(outer))                  # 5
""",
        trap="A merge can return MORE rows than the left table. Each left row is repeated once for "
             "every matching right row, so a key that appears 3 times on the right triples it. "
             "Check the right key is unique, or pass `validate='many_to_one'`."),
    "concat": lesson(
        "Monthly files with the same columns need to become one table. `pd.concat` stacks frames on "
        "top of each other or glues them side by side.",
        ["`pd.concat([a, b])` stacks the rows of `b` under the rows of `a`; it takes a list of "
         "frames, so any number can be stacked in one call.",
         "Each frame keeps its old row labels, so the result can have repeated labels like 0, 1, 0; "
         "pass `ignore_index=True` to renumber the rows 0 to n-1.",
         "Columns are matched by name and the result has the union of all columns; a frame that "
         "lacks a column gets `NaN` there.",
         "`axis=1` places the frames side by side instead, lining the rows up by index label.",
         "`concat` only stacks or glues by labels, while `merge` matches rows by the values of a "
         "key column: use `concat` for more rows of the same kind, `merge` to look up related data."],
        example="""
import pandas as pd
jan = pd.DataFrame({"amt": [10, 20]})
feb = pd.DataFrame({"amt": [30], "tip": [5]})
r = pd.concat([jan, feb])
print(r.index.tolist())            # [0, 1, 0]
print(r["tip"].tolist())           # [nan, nan, 5.0]
r = pd.concat([jan, feb], ignore_index=True)
print(r.index.tolist())            # [0, 1, 2]
city = pd.DataFrame({"city": ["Pune", "Goa"]})
print(pd.concat([jan, city], axis=1).shape)   # (2, 2)
""",
        trap="Without `ignore_index=True` the stacked table has duplicate index labels, so "
             "`r.loc[0]` returns several rows instead of one. Renumber while stacking unless the "
             "old labels mean something."),
    "reshape": lesson(
        "The same data can be wide (one column per month) or long (one row per month). Plots, "
        "group-bys and models often want one shape, reports the other, so you need to move between "
        "them.",
        ["Wide data has one column per measurement, such as `jan`, `feb`, `mar`; long (tidy) data "
         "has one row per observation, with a column naming the measurement and a column for its "
         "value.",
         "`df.melt(id_vars='store')` goes wide to long: `id_vars` stay as they are and every other "
         "column becomes rows of `variable` and `value` (rename them with `var_name` and "
         "`value_name`).",
         "`long.pivot(index=..., columns=..., values=...)` goes long to wide; it only rearranges, "
         "and a combination with no row becomes `NaN`.",
         "`pivot_table` also groups: when several rows land in one cell it combines them with "
         "`aggfunc`, which is the mean unless you say `aggfunc='sum'`.",
         "`pd.crosstab(a, b)` counts how often each pair of values occurs, and `df.explode('tags')` "
         "gives each item of a list-valued cell its own row."],
        example="""
import pandas as pd
wide = pd.DataFrame({"store": ["A", "B"],
                     "jan": [5, 6], "feb": [7, 8]})
long = wide.melt(id_vars="store", var_name="month",
                 value_name="sales")
print(long.shape)                  # (4, 3)
print(long.values.tolist()[:2])
# [['A', 'jan', 5], ['B', 'jan', 6]]
back = long.pivot(index="store", columns="month",
                  values="sales")
print(back.loc["A", "feb"])        # 7
""",
        trap="`pivot` cannot combine rows: if one (index, column) pair appears twice it raises "
             "`ValueError`. `pivot_table` accepts the repeats but quietly averages them, so set "
             "`aggfunc` on purpose when you want a total or a count."),
    "binning": lesson(
        "Models and dashboards often want groups such as age bands or low / medium / high spenders "
        "instead of raw numbers. `cut` and `qcut` turn a numeric column into such groups.",
        ["`pd.cut(s, bins=[0, 18, 60, 100])` places each value between the edges you give; n edges "
         "make n - 1 bins, so these four edges make three bins.",
         "`labels=['kid', 'adult', 'senior']` names the bins, one label per bin, and "
         "`labels=False` returns the bin numbers 0, 1, 2 instead.",
         "`pd.cut(s, 3)` with a number splits the range from min to max into 3 equal-WIDTH bins, so "
         "one very large value can leave most rows crowded into the first bin.",
         "`pd.qcut(s, 3)` cuts at quantiles so each bin holds about the same NUMBER of rows, which "
         "suits skewed data such as incomes.",
         "Bins are closed on the right: the bin `(0, 18]` includes 18 but not 0, so 18 lands in the "
         "first bin and 19 in the second."],
        example="""
import pandas as pd
ages = pd.Series([18, 19, 45, 70])
b = pd.cut(ages, bins=[0, 18, 60, 100],
           labels=["kid", "adult", "senior"])
print(b.tolist())
# ['kid', 'adult', 'adult', 'senior']
pay = pd.Series([10, 20, 30, 40, 50, 900])
print(pd.cut(pay, 3, labels=False).tolist())
# [0, 0, 0, 0, 0, 2]   equal width
print(pd.qcut(pay, 3, labels=False).tolist())
# [0, 0, 1, 1, 2, 2]   equal counts
""",
        trap="With edges you list yourself, the lowest edge is excluded: with `bins=[0, 18, 60]` a "
             "value of exactly 0 falls in no bin and becomes `NaN`. Pass `include_lowest=True` or "
             "start the edges below the minimum."),
    "datetime": lesson(
        "Sales per month, orders by weekday, a 7-day moving average: all of them need real dates, "
        "not text. You will learn to pull parts out of dates and to bucket data by time.",
        ["Dates read from a file are often plain text, which sorts character by character and has "
         "no `.dt` tools; convert the column with `pd.to_datetime` first.",
         "On a datetime column, `.dt.year`, `.dt.month` and `.dt.day_name()` pull out the parts; "
         "`.dt.month` is only 1 to 12, so the same month of two different years gets the same "
         "number.",
         "`NaT` (Not a Time) is the missing value for dates, the counterpart of `NaN`.",
         "`s.resample('MS').sum()` buckets a Series by calendar month and sums each bucket (`'MS'` "
         "labels by month start, `'ME'` by month end); it needs a DatetimeIndex, so on other "
         "indexes it raises `TypeError`.",
         "`s['2024-01']` selects all of January 2024 from a DatetimeIndex, and `s.rolling(3).mean()` "
         "averages each row with the 2 rows before it, giving `NaN` until 3 values exist."],
        example="""
import pandas as pd
d = pd.Series(["2024-01-26", "2024-08-15"])
d = pd.to_datetime(d)
print(d.dt.month.tolist())         # [1, 8]
print(d.dt.day_name().tolist())    # ['Friday', 'Thursday']
idx = pd.to_datetime(["2024-01-10", "2024-01-20",
                      "2024-03-05"])
s = pd.Series([1, 2, 4], index=idx)
print(s.resample("MS").sum().tolist())   # [3, 0, 4]
print(s["2024-01"].tolist())             # [1, 2]
print(s.rolling(2).mean().tolist())      # [nan, 1.5, 3.0]
""",
        trap="`resample(...).sum()` creates a bucket for every period in the range, and an empty "
             "one sums to 0. February above shows 0 although there was no data at all, which "
             "reads like a month with zero sales."),
    "ml-prep": lesson(
        "A model needs a clean table of numbers, and its test score is honest only if nothing from "
        "the test rows slipped into training. Both are decided in the pandas steps before the "
        "model.",
        ["Most models need numbers. One-hot encoding gives each category its own True/False "
         "column, where codes like 0, 1, 2 would invent an order and a distance between cities.",
         "`pd.get_dummies` does the one-hot step and returns `bool` columns in pandas 2 "
         "(`dtype=int` gives 0/1); `drop_first=True` drops one column, which the others imply.",
         "Leakage means training uses information it will not have in real use. A fill value such "
         "as a mean must be computed on the training rows only, then reused on the test rows.",
         "Split time-ordered data by time (train on earlier dates, test on later ones), and for "
         "rare classes pass `stratify=y` to `train_test_split` so both parts keep the class ratio.",
         "Whole-column operations like `df['a'] + df['b']` run in fast compiled code; "
         "`df.iterrows()` builds a Series per row and is far slower, and `itertuples()` is the "
         "quicker choice when you must loop."],
        example="""
import pandas as pd
train = pd.DataFrame({"city": ["Pune", "Goa", "Pune"]})
test = pd.DataFrame({"city": ["Pune", "Delhi"]})
d = pd.get_dummies(train)
print(d.columns.tolist())    # ['city_Goa', 'city_Pune']
print(d.dtypes.iloc[0])      # bool
print(pd.get_dummies(test).columns.tolist())
# ['city_Delhi', 'city_Pune']
age = pd.Series([20.0, None, 40.0])     # training rows
print(age.fillna(age.mean()).tolist())
# [20.0, 30.0, 40.0]
""",
        trap="`get_dummies` only knows the categories it sees. Called separately on train and "
             "test it produces different columns (above, test has no `city_Goa` and gains "
             "`city_Delhi`), so the model gets the wrong inputs. Reuse the training columns."),
    "windows": lesson(
        "A 7-day moving average smooths a noisy sales line, and a running average sums up "
        "everything so far. Window methods compute such values row by row.",
        ["`s.rolling(3).mean()` gives, for each row, the mean of that row and the 2 rows before "
         "it; the window slides down one row at a time.",
         "A rolling result is `NaN` until the window is full; `min_periods=1` returns a value as "
         "soon as one observation is present.",
         "`s.expanding().mean()` uses every row from the start up to the current one, a window "
         "that only grows.",
         "`s.ewm(alpha=0.5, adjust=False).mean()` weights recent rows more: each result is alpha "
         "times the new value plus (1 - alpha) times the previous result.",
         "An integer window counts rows, whatever the dates are; an offset window such as "
         "`rolling('7D')` covers the last 7 days of time and needs a sorted DatetimeIndex."],
        example="""
import pandas as pd
s = pd.Series([2.0, 4.0, 6.0, 8.0])
print(s.rolling(2).mean().tolist())
# [nan, 3.0, 5.0, 7.0]
print(s.rolling(2, min_periods=1).mean().tolist())
# [2.0, 3.0, 5.0, 7.0]
print(s.expanding().mean().tolist())
# [2.0, 3.0, 4.0, 5.0]
print(s.ewm(alpha=0.5, adjust=False).mean().tolist())
# [2.0, 3.0, 4.5, 6.25]
""",
        trap="`rolling(7, center=True)` puts the current row in the middle, so each value also uses "
             "the 3 rows AFTER it. That looks smoother on a chart, but as a model feature it "
             "hands the model future data it will not have when predicting."),
    "ml-features": lesson(
        "Features like \"what this user spent last time\" make a model strong, but one careless line "
        "lets a row see its own answer or the future. Here is how to build them so each row uses "
        "only its past.",
        ["A feature leaks when it is computed from data that will not exist at prediction time: "
         "the row's own label, later rows, or the test set.",
         "A lag feature is the previous value for the same entity: sort by entity and time, then "
         "use `df.groupby('user')['amt'].shift(1)`, because a plain `shift(1)` hands one user's "
         "last value to the next user.",
         "For a rolling feature, shift first and roll second, `s.shift(1).rolling(3).mean()`, so "
         "the window ends at the previous row and never holds the current value.",
         "An aggregate over the whole table, such as a user's total spend across all dates, "
         "includes events that happen after the row; a value worked out inside one row, like "
         "price / qty, is safe.",
         "Anything learned from data (category counts, target means) is fitted on training rows "
         "and reused on test rows; a target encoding must come from other rows or other folds, "
         "never from the row's own label."],
        example="""
import pandas as pd
df = pd.DataFrame({"user": ["A", "A", "A", "B", "B"],
                   "amt": [10, 20, 30, 70, 90]})
print(df["amt"].shift(1).tolist())
# [nan, 10.0, 20.0, 30.0, 70.0]   B starts with A's 30
g = df.groupby("user")["amt"]
print(g.shift(1).tolist())
# [nan, 10.0, 20.0, nan, 70.0]
f = g.transform(lambda s: s.shift(1).rolling(2).mean())
print(f.tolist())
# [nan, nan, 15.0, nan, nan]
""",
        trap="`s.rolling(3).mean()` with no `shift(1)` includes the current row. When that column "
             "is also what you predict, the feature already contains the answer: validation "
             "scores look excellent and the live model does badly."),
}

QUESTIONS = [
    # ------------------------------------------------------------------ missing
    mcq("What does NaN stand for in pandas?",
        ["Not a Number: a marker for a missing value",
         "Null and None: a marker for an empty string",
         "Not a Name: a marker for an unnamed column",
         "New and Null: a marker for a freshly added row"], 0,
        "It's a special float value.",
        "NaN (Not a Number) is a special floating-point value that pandas uses to mark missing data. It is not 0 and not an empty string.",
        analogy="Like NULL in a SQL table: 'we don't know this value'.",
        topic="missing", level=1),
    out("""import pandas as pd
import numpy as np
df = pd.DataFrame({"a": [1, np.nan, 3], "b": [None, "x", "y"]})
print(df.isna().sum().tolist())""",
        ["[1, 1]", "[0, 0]", "[1, 0]", "[2]"], 0,
        "isna() marks each missing cell True; sum() counts the Trues per column.",
        "Column a has one NaN, column b has one None; isna() treats both as missing, so each column counts 1.",
        topic="missing", level=1),
    out("""import pandas as pd
import numpy as np
df = pd.DataFrame({"a": [1, np.nan, 3], "b": [4, 5, np.nan]})
print(df.dropna().shape)""",
        ["(1, 2)", "(3, 2)", "(2, 2)", "(0, 2)"], 0,
        "dropna() removes a row if ANY of its values is missing.",
        "Row 1 has NaN in a, row 2 has NaN in b. Only row 0 is complete, so 1 row is left.",
        diagram="""
     a     b     any NaN?   dropna()
0    1     4     no         kept
1   NaN    5     yes        dropped
2    3    NaN    yes        dropped""",
        topic="missing", level=1),
    out("""import pandas as pd
import numpy as np
s = pd.Series([1, np.nan, 3])
print(s.fillna(0).tolist())""",
        ["[1.0, 0.0, 3.0]", "[1, 0, 3]", "[1.0, nan, 3.0]", "[1.0, 3.0]"], 0,
        "fillna replaces missing values; the dtype stays float.",
        "fillna(0) puts 0 where NaN was. The Series was float64 because of the NaN, and it stays float64 after filling.",
        topic="missing", level=1),
    out("""import numpy as np
print(np.nan == np.nan, None == None)""",
        ["False True", "True True", "False False", "True False"], 0,
        "NaN is defined as not equal to anything, even itself.",
        "By the IEEE float rules NaN != NaN, so == can never find missing values. None == None is True in Python. Always use isna() to test for missing.",
        topic="missing", level=1),
    tf("`df[df['a'] == np.nan]` returns the rows where column a is missing.", False,
        "What is NaN == NaN?",
        "Every comparison with NaN is False, so the mask is all False and you get an empty frame. Use df[df['a'].isna()].",
        topic="missing", level=2),
    out("""import pandas as pd
import numpy as np
df = pd.DataFrame({"a": [1, np.nan, np.nan], "b": [4, 5, np.nan]})
print(df.dropna(how="all").shape, df.dropna(subset=["b"]).shape, df.dropna(thresh=1).shape)""",
        ["(2, 2) (2, 2) (2, 2)", "(1, 2) (2, 2) (2, 2)", "(2, 2) (1, 2) (3, 2)", "(3, 2) (2, 2) (1, 2)"], 0,
        "how='all' needs every value missing; subset limits which columns are checked; thresh = minimum non-missing values to keep.",
        "Only row 2 is all-NaN, so how='all' keeps 2 rows. subset=['b'] drops row 2 only. thresh=1 keeps rows with at least 1 value: rows 0 and 1.",
        topic="missing", level=2),
    out("""import pandas as pd
import numpy as np
s = pd.Series([1, np.nan, np.nan, 4])
print(s.ffill().tolist(), s.bfill().tolist())""",
        ["[1.0, 1.0, 1.0, 4.0] [1.0, 4.0, 4.0, 4.0]", "[1.0, 4.0, 4.0, 4.0] [1.0, 1.0, 1.0, 4.0]", "[1.0, 1.0, nan, 4.0] [1.0, nan, 4.0, 4.0]", "[1.0, 2.5, 2.5, 4.0] [1.0, 2.5, 2.5, 4.0]"], 0,
        "ffill carries the last seen value forward; bfill pulls the next value backward.",
        "ffill copies 1 down into the gaps; bfill copies 4 up. Both are typical for time series (e.g. last known price).",
        diagram="""
value   ffill   bfill
  1       1       1
 NaN      1 v     4 ^
 NaN      1 v     4 ^
  4       4       4""",
        topic="missing", level=2),
    out("""import pandas as pd
import numpy as np
s = pd.Series([1, np.nan, 3])
print(s.sum(), s.mean(), s.sum(skipna=False))""",
        ["4.0 2.0 nan", "nan nan nan", "4.0 1.3333333333333333 nan", "4.0 2.0 4.0"], 0,
        "Aggregations skip NaN unless you tell them not to.",
        "skipna=True is the default: sum is 1+3 and mean divides by the 2 present values. With skipna=False a single NaN poisons the result.",
        topic="missing", level=2),
    out("""import pandas as pd
import numpy as np
print(pd.Series([np.nan, np.nan]).sum(), pd.Series([np.nan, np.nan]).mean())""",
        ["0.0 nan", "nan nan", "0.0 0.0", "nan 0.0"], 0,
        "The sum of nothing is the 'empty' value for addition.",
        "With all values skipped, sum returns 0.0 (sum of an empty set), but mean returns NaN (0/0). Use sum(min_count=1) to get NaN for an all-missing group.",
        topic="missing", level=3),
    out("""import pandas as pd
import numpy as np
df = pd.DataFrame({"a": [1, np.nan], "b": [np.nan, 2]})
print(df.fillna({"a": 0, "b": -1}).values.tolist())""",
        ["[[1.0, -1.0], [0.0, 2.0]]", "[[1.0, 0.0], [-1.0, 2.0]]", "[[1, -1], [0, 2]]", "TypeError"], 0,
        "A dict lets you give each column its own fill value.",
        "fillna({'a': 0, 'b': -1}) fills a's NaN with 0 and b's NaN with -1.",
        topic="missing", level=2),
    out("""import pandas as pd
s = pd.Series(["x", None, "y"])
print(s.dtype, s.isna().tolist(), s.fillna("missing").tolist())""",
        ["object [False, True, False] ['x', 'missing', 'y']", "object [False, False, False] ['x', None, 'y']", "string [False, True, False] ['x', 'missing', 'y']", "float64 [False, True, False] ['x', 'missing', 'y']"], 0,
        "None in a text column stays None, but isna() still recognises it.",
        "In an object column None is kept as None, and pandas treats both None and NaN as missing for isna/fillna/dropna.",
        topic="missing", level=2),
    out("""import pandas as pd
import numpy as np
s = pd.Series([1.0, np.nan, 3.0])
print(s.interpolate().tolist())""",
        ["[1.0, 2.0, 3.0]", "[1.0, 1.0, 3.0]", "[1.0, 3.0, 3.0]", "[1.0, nan, 3.0]"], 0,
        "interpolate draws a straight line between the neighbours.",
        "Linear interpolation fills the gap with the midpoint of 1 and 3, which is 2.",
        topic="missing", level=3),
    out("""import pandas as pd
s = pd.Series(["", " ", "n/a", "ok"])
print(s.isna().sum(), s.replace({"": None, " ": None, "n/a": None}).isna().sum())""",
        ["0 3", "3 3", "1 3", "0 0"], 0,
        "To pandas, an empty string is a perfectly valid value.",
        "'', ' ' and 'n/a' are strings, not missing. Real data often hides missing values like this; replace them (or use na_values= in read_csv) before counting NaN.",
        topic="missing", level=3),
    mcq("A sensor column has 40% missing values. Which first step is most sensible before training a model?",
        ["Find out why they are missing, then drop or impute",
         "Drop every row that has a missing value, then train",
         "Replace each missing value with 0, then train",
         "Fill each gap with the mean of all rows, then train"], 0,
        "What does each quick fix do to 40% of the column?",
        "Dropping 40% of rows loses data and may bias it, filling with 0 invents values, and a mean over all rows hides the cause and uses the test rows too. Understand the cause first, consider a missing-indicator column, and impute using training-set statistics only. Many scikit-learn models reject NaN; even with one that accepts it, a broken sensor is worth knowing about.",
        topic="missing", level=3),
    out("""import pandas as pd
import numpy as np
s = pd.Series([1, np.nan, 3], dtype="float64")
print(s.isna().sum(), (s.astype("Int64")).isna().sum(), s.astype("Int64").dtype)""",
        ["1 1 Int64", "1 0 Int64", "1 1 int64", "IntCastingNaNError"], 0,
        "The nullable Int64 type has its own missing marker.",
        "astype('Int64') converts NaN to pd.NA and keeps it missing. astype('int64') on the same Series would raise IntCastingNaNError.",
        topic="missing", level=3),
    out("""import pandas as pd
import numpy as np
s = pd.Series([1, np.nan, 3])
print(s.astype("int64"))""",
        ["IntCastingNaNError", "ValueError", "0    1\n1    0\n2    3\ndtype: int64", "TypeError"], 0,
        "Where would the NaN go in a plain int64 array?",
        "A NumPy int64 array has no way to store NaN, so pandas raises IntCastingNaNError ('Cannot convert non-finite values (NA or inf) to integer'). Fill first, or use 'Int64'.",
        topic="missing", level=4),

    # ------------------------------------------------------------------ duplicates
    out("""import pandas as pd
df = pd.DataFrame({"id": [1, 1, 2], "v": ["a", "a", "b"]})
print(df.duplicated().tolist(), len(df.drop_duplicates()))""",
        ["[False, True, False] 2", "[True, True, False] 2", "[False, True, False] 3", "[False, False, False] 3"], 0,
        "By default the FIRST occurrence is not counted as a duplicate.",
        "duplicated() marks repeats after the first (keep='first'). drop_duplicates removes them, leaving 2 rows.",
        analogy="SQL: SELECT DISTINCT * FROM df.",
        topic="duplicates", level=1),
    out("""import pandas as pd
s = pd.Series(["cat", "dog", "cat", "cat"])
print(s.value_counts().to_dict())""",
        ["{'cat': 3, 'dog': 1}", "{'dog': 1, 'cat': 3}", "{'cat': 1, 'dog': 1}", "[3, 1]"], 0,
        "value_counts counts each distinct value, most frequent first.",
        "cat appears 3 times, dog once. The result is sorted by count, descending.",
        analogy="SQL: SELECT v, COUNT(*) FROM t GROUP BY v ORDER BY 2 DESC.",
        topic="duplicates", level=1),
    out("""import pandas as pd
s = pd.Series(["cat", "dog", "cat", "cat"])
print(s.value_counts(normalize=True).tolist(), s.nunique())""",
        ["[0.75, 0.25] 2", "[3, 1] 2", "[0.75, 0.25] 4", "[0.5, 0.5] 2"], 0,
        "normalize turns counts into fractions.",
        "normalize=True divides by the total (3/4, 1/4). nunique counts distinct values: 2. Handy for checking class balance.",
        topic="duplicates", level=2),
    out("""import pandas as pd
s = pd.Series(["a", "b", "a", None])
print(s.value_counts().sum(), s.value_counts(dropna=False).sum())""",
        ["3 4", "4 4", "3 3", "4 3"], 0,
        "value_counts hides missing values unless asked.",
        "dropna=True is the default, so None isn't counted (3). dropna=False adds a row for the missing value (4).",
        topic="duplicates", level=2),
    out("""import pandas as pd
df = pd.DataFrame({"email": ["a@x", "b@x", "a@x"], "ts": [1, 2, 3]})
print(df.drop_duplicates(subset="email", keep="last")["ts"].tolist())""",
        ["[2, 3]", "[1, 2]", "[3]", "[1, 2, 3]"], 0,
        "subset picks which columns define 'same'; keep picks which copy survives.",
        "Rows are duplicates if email matches. keep='last' keeps the later a@x (ts 3); b@x is unique. Survivors keep their original order: ts 2, then 3.",
        topic="duplicates", level=2),
    out("""import pandas as pd
df = pd.DataFrame({"id": [1, 1, 2]})
print(df.duplicated(keep=False).tolist())""",
        ["[True, True, False]", "[False, True, False]", "[True, False, False]", "[False, False, False]"], 0,
        "keep=False means no copy is treated as the original.",
        "keep=False marks every row that has a twin, useful for inspecting ALL conflicting records.",
        topic="duplicates", level=3),
    tf("`df.duplicated()` with no arguments compares only the first column.", False,
        "What does 'duplicate row' mean by default?",
        "With no subset, a row is a duplicate only if ALL its columns match an earlier row.",
        topic="duplicates", level=1),
    out("""import pandas as pd
s = pd.Series(["Pune", "pune ", "PUNE"])
print(s.nunique(), s.str.strip().str.lower().nunique())""",
        ["3 1", "1 1", "3 3", "2 1"], 0,
        "Exact string matching is case- and space-sensitive.",
        "The three strings differ by case and a trailing space, so they count as 3 distinct values. Normalising with strip + lower makes them one.",
        topic="duplicates", level=3),
    mcq("Why can duplicate rows between your train and test sets make a model look better than it is?",
        ["The model is tested on rows it already saw in training",
         "The model trains for longer, so it fits the data better",
         "The test set gets larger, so its score is less noisy",
         "The training set gets larger, so the model learns more"], 0,
        "What is a test set supposed to measure?",
        "If the same record sits in both sets, the test is no longer 'unseen data'. Deduplicate (or split by entity, e.g. user_id) before splitting.",
        topic="duplicates", level=3),

    # ------------------------------------------------------------------ types
    out("""import pandas as pd
s = pd.Series(["10", "20", "30"])
print(s.astype(int).sum())""",
        ["60", "102030", "TypeError", "'102030'"], 0,
        "Convert the text to numbers first.",
        "astype(int) turns '10', '20', '30' into integers, so sum is 60. Without it, summing strings concatenates them.",
        topic="types", level=1),
    out("""import pandas as pd
s = pd.Series(["1", "two", "3"])
print(pd.to_numeric(s, errors="coerce").tolist())""",
        ["[1.0, nan, 3.0]", "[1, 'two', 3]", "ValueError", "[1, 0, 3]"], 0,
        "errors='coerce' turns anything unparseable into missing.",
        "'two' can't be parsed, so it becomes NaN, and NaN makes the column float64.",
        topic="types", level=1),
    out("""import pandas as pd
s = pd.Series(["1", "two", "3"])
print(s.astype(int))""",
        ["ValueError", "TypeError", "0    1\n1    0\n2    3\ndtype: int64", "KeyError"], 0,
        "astype has no 'skip bad values' option.",
        "int('two') fails, so astype raises ValueError. Use pd.to_numeric(errors='coerce') when the data may be dirty.",
        topic="types", level=2),
    fill("Complete to parse dirty numbers, turning bad ones into NaN: `pd.to_numeric(s, errors=\"____\")`",
        "coerce",
        "Force them, and give up gracefully.",
        "errors='coerce' converts unparseable entries to NaN instead of raising.",
        topic="types", level=1),
    out("""import pandas as pd
s = pd.Series(["$1,200", "$350"])
print(s.str.replace("[$,]", "", regex=True).astype(int).tolist())""",
        ["[1200, 350]", "ValueError", "['1200', '350']", "[1.2, 350]"], 0,
        "Remove the characters that aren't digits first.",
        "The regex [$,] removes dollar signs and commas, leaving '1200' and '350', which astype(int) converts.",
        topic="types", level=2),
    out("""import pandas as pd
s = pd.Series(["2024-01-05", "2024-03-20"])
d = pd.to_datetime(s)
print(d.dtype, (d[1] - d[0]).days)""",
        ["datetime64[ns] 75", "object 75", "datetime64[ns] 74", "TypeError"], 0,
        "Once parsed, subtracting dates gives a Timedelta.",
        "to_datetime gives datetime64[ns]. Jan 5 -> Mar 20 in the leap year 2024: 26 (rest of Jan) + 29 (Feb) + 20 = 75 days.",
        topic="types", level=2),
    out("""import pandas as pd
s = pd.Series(["05/01/2024", "06/01/2024"])
print(pd.to_datetime(s).dt.month.tolist(), pd.to_datetime(s, dayfirst=True).dt.month.tolist())""",
        ["[5, 6] [1, 1]", "[1, 1] [5, 6]", "[5, 6] [5, 6]", "[1, 1] [1, 1]"], 0,
        "By default pandas reads 05/01 as month/day (US style).",
        "Default parsing is month-first, giving May and June. dayfirst=True reads them as 5 Jan and 6 Jan. Always pass format= or dayfirst for non-US data.",
        topic="types", level=3),
    out("""import pandas as pd
s = pd.Series(["2024-01-05", "not a date"])
print(pd.to_datetime(s, errors="coerce").isna().tolist())""",
        ["[False, True]", "[False, False]", "ValueError", "[True, True]"], 0,
        "Same errors='coerce' idea as to_numeric.",
        "Unparseable dates become NaT (Not a Time), the datetime version of NaN.",
        topic="types", level=2),
    out("""import pandas as pd
s = pd.Series(["yes", "no", "yes"])
print(s.astype(bool).tolist(), s.map({"yes": True, "no": False}).tolist())""",
        ["[True, True, True] [True, False, True]", "[True, False, True] [True, False, True]", "ValueError", "[False, False, False] [True, False, True]"], 0,
        "bool('no') in Python is...?",
        "astype(bool) uses Python truthiness: every non-empty string is True, including 'no'. Map explicitly instead.",
        topic="types", level=3),
    out("""import pandas as pd
s = pd.Series([1.9, -1.9])
print(s.astype(int).tolist(), s.round().astype(int).tolist())""",
        ["[1, -1] [2, -2]", "[2, -2] [2, -2]", "[1, -2] [2, -2]", "[1, -1] [1, -1]"], 0,
        "Casting float to int truncates toward zero.",
        "astype(int) chops off the decimals (1.9 -> 1, -1.9 -> -1). Round first if you want nearest.",
        topic="types", level=3),
    out("""import pandas as pd
s = pd.Series([1, 2, 300])
print(pd.to_numeric(s, downcast="integer").dtype)""",
        ["int16", "int8", "int64", "uint8"], 0,
        "It picks the smallest signed type that can hold every value.",
        "300 doesn't fit in int8 (max 127), so downcast picks int16. Unlike astype('int8'), downcasting never overflows.",
        topic="types", level=3),
    out("""import pandas as pd
s = pd.Series([1, 2.5, "3"])
print(s.dtype, pd.to_numeric(s).dtype)""",
        ["object float64", "float64 float64", "object object", "ValueError"], 0,
        "One string makes the whole column object.",
        "A mix of int, float and str can only be object. to_numeric parses '3' and returns float64.",
        topic="types", level=2),
    out("""import pandas as pd
s = pd.Series(["2024-01-05 10:00", "2024-01-05"])
print(pd.to_datetime(s, format="%Y-%m-%d %H:%M", errors="coerce").isna().tolist())""",
        ["[False, True]", "[False, False]", "ValueError", "[True, True]"], 0,
        "With an explicit format, a value must match it exactly.",
        "The second string has no time part, so it fails the format and is coerced to NaT. An explicit format is faster and catches inconsistent data; format='mixed' would parse both.",
        topic="types", level=4),

    # ------------------------------------------------------------------ strings
    out("""import pandas as pd
s = pd.Series([" ann ", "BOB"])
print(s.str.strip().str.title().tolist())""",
        ["['Ann', 'Bob']", "[' Ann ', 'Bob']", "['ann', 'bob']", "AttributeError"], 0,
        ".str methods work on every element, and can be chained.",
        "strip removes surrounding spaces; title capitalises each word.",
        topic="strings", level=1),
    tf("To call a string method like `.lower()` on every value of a Series, you write `s.str.lower()`.", True,
        "A Series isn't a string, so the string methods live under an accessor.",
        "The .str accessor applies the string method to each element and skips missing values. s.lower() would raise AttributeError.",
        topic="strings", level=1),
    out("""import pandas as pd
s = pd.Series(["apple pie", "banana", "apple tart"])
print(s.str.contains("apple").sum(), s.str.startswith("ban").tolist())""",
        ["2 [False, True, False]", "1 [False, True, False]", "2 [True, False, True]", "3 [False, True, False]"], 0,
        "contains gives a boolean per row; summing Trues counts them.",
        "Two strings contain 'apple'. startswith('ban') is True only for banana.",
        analogy="SQL: WHERE name LIKE '%apple%'.",
        topic="strings", level=1),
    out("""import pandas as pd
s = pd.Series(["Ann Lee", "Bob Ray"])
parts = s.str.split(" ", expand=True)
print(parts.shape, parts[1].tolist())""",
        ["(2, 2) ['Lee', 'Ray']", "(2,) ['Lee', 'Ray']", "(2, 1) ['Ann Lee', 'Bob Ray']", "KeyError"], 0,
        "expand=True turns the pieces into columns.",
        "split with expand=True returns a DataFrame with one column per piece (labelled 0, 1). Without expand you get a Series of lists.",
        topic="strings", level=2),
    out("""import pandas as pd
s = pd.Series(["a.b", "axb"])
print(s.str.contains(".", regex=False).tolist(), s.str.contains(".").tolist())""",
        ["[True, False] [True, True]", "[True, False] [True, False]", "[True, True] [True, True]", "[True, True] [True, False]"], 0,
        "contains treats the pattern as a regular expression by default.",
        "In regex '.' means 'any character', so both strings match. regex=False searches for a literal dot.",
        topic="strings", level=3),
    out("""import pandas as pd
s = pd.Series(["apple", None, "kiwi"])
print(s.str.len().tolist())""",
        ["[5.0, nan, 4.0]", "[5, 0, 4]", "TypeError", "[5, None, 4]"], 0,
        ".str methods pass missing values through.",
        "The None stays missing (NaN), and NaN makes the result float64.",
        topic="strings", level=2),
    out("""import pandas as pd
s = pd.Series(["apple", None, "kiwi"])
print(s[s.str.contains("a")])""",
        ["ValueError", "0    apple\ndtype: object", "TypeError", "KeyError"], 0,
        "What does contains return for the None row, and can a mask contain that?",
        "contains gives [True, NaN, False]; the mask has a missing value, so boolean indexing raises ValueError ('Cannot mask with non-boolean array containing NA / NaN values'). Pass na=False.",
        topic="strings", level=3),
    out("""import pandas as pd
s = pd.Series(["order-17", "order-305"])
print(s.str.extract(r"(\\d+)")[0].astype(int).tolist())""",
        ["[17, 305]", "['17', '305']", "[1, 3]", "ValueError"], 0,
        "extract returns the regex capture group as a column.",
        "str.extract with one group returns a DataFrame whose column 0 holds '17' and '305'; astype(int) makes them numbers.",
        topic="strings", level=3),
    out("""import pandas as pd
s = pd.Series(["Hello"])
print(s.str[1:3].tolist(), s.str[0].tolist())""",
        ["['el'] ['H']", "['ell'] ['H']", "TypeError", "['He'] ['e']"], 0,
        ".str also supports slicing each string.",
        "s.str[1:3] slices every string like Python ('el'); s.str[0] takes the first character.",
        topic="strings", level=2),
    out("""import pandas as pd
s = pd.Series([" a", "b "])
print((s == "a").sum(), (s.str.strip() == "a").sum())""",
        ["0 1", "1 1", "0 0", "2 1"], 0,
        "Invisible whitespace breaks equality.",
        "' a' is not equal to 'a'. Stray spaces from CSVs and forms are the #1 reason filters or merges silently miss rows.",
        topic="strings", level=2),
    mcq("Why is `s.str.lower()` not truly vectorised the way `s * 2` is for numbers?",
        ["An object column is still looped over string by string in Python",
         "An object column is copied to disk before each string method",
         "An object column is sorted first so equal strings are done once",
         "An object column is converted to numbers and back on each call"], 0,
        "How are strings stored in an object column?",
        "An object column holds pointers to Python strings, so .str methods are a convenient Python-level loop (they handle NaN for you). The pyarrow-backed 'string[pyarrow]' dtype can run many string ops in compiled code.",
        topic="strings", level=4),

    # ------------------------------------------------------------------ groupby
    mcq("What does `df.groupby('city')['sales'].sum()` do?",
        ["Returns one total of sales per city",
         "Sorts the rows by city, then by sales",
         "Adds a running total of sales to each row",
         "Returns one total of sales for all cities"], 0,
        "Split, apply, combine.",
        "groupby splits rows into one group per city, applies sum to each group's sales, and combines the results into a Series indexed by city.",
        analogy="SQL: SELECT city, SUM(sales) FROM df GROUP BY city.",
        diagram="""
split          apply         combine
Pune  5 \\
Pune  7 / ->  sum = 12  \\
Goa   3   ->  sum =  3  +->  Goa 3, Pune 12""",
        topic="groupby", level=1),
    out("""import pandas as pd
df = pd.DataFrame({"city": ["Pune", "Goa", "Pune"], "sales": [5, 3, 7]})
print(df.groupby("city")["sales"].sum().to_dict())""",
        ["{'Goa': 3, 'Pune': 12}", "{'Pune': 12, 'Goa': 3}", "{'Pune': 5, 'Goa': 3}", "15"], 0,
        "Group keys come back sorted.",
        "Pune 5 + 7 = 12, Goa 3. groupby sorts keys by default (sort=True), so Goa comes first.",
        topic="groupby", level=1),
    out("""import pandas as pd
df = pd.DataFrame({"city": ["Pune", "Goa", "Pune"], "sales": [5, 3, 7]})
r = df.groupby("city")["sales"].mean()
print(type(r).__name__, r.index.name)""",
        ["Series city", "DataFrame city", "Series None", "DataFrame None"], 0,
        "One column selected, one value per group.",
        "Selecting a single column before aggregating gives a Series, indexed by the group key, whose index name is 'city'.",
        topic="groupby", level=2),
    out("""import pandas as pd
df = pd.DataFrame({"city": ["Pune", "Goa", "Pune"], "sales": [5, 3, 7]})
r = df.groupby("city", as_index=False)["sales"].sum()
print(r.columns.tolist(), r.shape)""",
        ["['city', 'sales'] (2, 2)", "['sales'] (2, 1)", "['city', 'sales'] (3, 2)", "['sales'] (2,)"], 0,
        "as_index=False keeps the key as a normal column.",
        "With as_index=False the result is a DataFrame with city as a column (like SQL output), not as the index. Same as .sum().reset_index().",
        topic="groupby", level=2),
    out("""import pandas as pd
df = pd.DataFrame({"city": ["Pune", "Goa", "Pune"], "sales": [5, 3, 7]})
r = df.groupby("city")["sales"].agg(["sum", "mean", "max"])
print(r.loc["Pune"].tolist())""",
        ["[12.0, 6.0, 7.0]", "[12, 6, 7]", "[5, 7, 12]", "KeyError"], 0,
        "A row of a DataFrame is a Series with one dtype.",
        "agg with a list gives one column per function. The Pune row holds 12, 6.0 and 7; since the mean is a float, the row Series is float64.",
        topic="groupby", level=2),
    out("""import pandas as pd
df = pd.DataFrame({"city": ["Pune", "Goa", "Pune"], "sales": [5, 3, 7], "qty": [1, 2, 3]})
r = df.groupby("city").agg(total=("sales", "sum"), orders=("qty", "count"))
print(r.columns.tolist(), r.loc["Pune", "total"])""",
        ["['total', 'orders'] 12", "[('sales', 'sum'), ('qty', 'count')] 12", "['sales', 'qty'] 12", "TypeError"], 0,
        "Named aggregation: new_name=(column, function).",
        "Named aggregation gives flat, readable column names (like SQL's SUM(sales) AS total) instead of a MultiIndex.",
        topic="groupby", level=2),
    out("""import pandas as pd
df = pd.DataFrame({"city": ["P", "P", "G", "G"], "year": [1, 2, 1, 1], "s": [1, 2, 3, 4]})
r = df.groupby(["city", "year"])["s"].sum()
print(r.index.nlevels, r.to_dict())""",
        ["2 {('G', 1): 7, ('P', 1): 1, ('P', 2): 2}", "1 {'G': 7, 'P': 3}", "2 {('P', 1): 1, ('P', 2): 2, ('G', 1): 7}", "2 {'G1': 7, 'P1': 1, 'P2': 2}"], 0,
        "Grouping by two columns gives a two-level key.",
        "The result is indexed by a MultiIndex of (city, year) tuples, sorted. G/1 has 3 + 4 = 7.",
        topic="groupby", level=2),
    out("""import pandas as pd
df = pd.DataFrame({"g": ["a", "a", "b"], "txt": ["x", "y", "z"], "v": [1, 2, 3]})
r = df.groupby("g").sum()
print(r.loc["a", "txt"], r.loc["a", "v"])""",
        ["xy 3", "nan 3", "TypeError", "x 3"], 0,
        "What does + mean for strings?",
        "sum on an object column concatenates the strings, so 'x' + 'y' = 'xy'. Select the numeric columns first, or pass numeric_only=True, to avoid surprises.",
        topic="groupby", level=3),
    out("""import pandas as pd
df = pd.DataFrame({"g": ["a", "a", "b"], "txt": ["x", "y", "z"], "v": [1, 2, 3]})
print(df.groupby("g").mean())""",
        ["TypeError", "   v\ng   \na  1.5\nb  3.0", "ValueError", "     txt    v\ng          \na    NaN  1.5\nb    NaN  3.0"], 0,
        "pandas 2.x no longer silently drops columns it can't average.",
        "Since pandas 2.0, numeric_only defaults to False, so mean() tries to average the text column and raises TypeError. Use numeric_only=True or select ['v'] first.",
        topic="groupby", level=3),
    fill("To get per-group totals with the key as a normal column (like SQL output), pass `as_index=____` to groupby.",
        "False",
        "The opposite of the default.",
        "groupby(..., as_index=False) returns the keys as columns instead of the index.",
        topic="groupby", level=2),
    out("""import pandas as pd
df = pd.DataFrame({"g": ["b", "a", "b"], "v": [1, 2, 3]})
print(list(df.groupby("g", sort=False).groups.keys()))""",
        ["['b', 'a']", "['a', 'b']", "['b', 'a', 'b']", "[0, 1, 2]"], 0,
        "sort=False keeps keys in order of first appearance.",
        "With sort=False, keys follow first appearance (b, then a). It can also speed up large groupbys.",
        topic="groupby", level=3),
    out("""import pandas as pd
df = pd.DataFrame({"g": ["a", "a", "b"], "v": [1, 5, 3]})
print(df.groupby("g")["v"].agg(lambda s: s.max() - s.min()).to_dict())""",
        ["{'a': 4, 'b': 0}", "{'a': 5, 'b': 3}", "{'a': 1, 'b': 3}", "TypeError"], 0,
        "agg can take any function that reduces a Series to one value.",
        "The custom function computes the range per group: a 5-1 = 4, b 3-3 = 0.",
        topic="groupby", level=2),
    out("""import pandas as pd
df = pd.DataFrame({"g": ["a", "a", "b"], "v": [1, 5, 3]})
print(df.groupby("g").filter(lambda grp: grp["v"].sum() > 4)["v"].tolist())""",
        ["[1, 5]", "[3]", "[6]", "[1, 5, 3]"], 0,
        "filter keeps or drops whole groups.",
        "Group a sums to 6 (> 4) and is kept with all its rows; group b sums to 3 and is dropped.",
        analogy="SQL: HAVING SUM(v) > 4, but returning the original rows.",
        topic="groupby", level=3),

    # ------------------------------------------------------------------ groupby-advanced
    out("""import pandas as pd
import numpy as np
df = pd.DataFrame({"g": ["a", "a", "b"], "v": [1, np.nan, 3]})
print(df.groupby("g").size().to_dict(), df.groupby("g")["v"].count().to_dict())""",
        ["{'a': 2, 'b': 1} {'a': 1, 'b': 1}", "{'a': 2, 'b': 1} {'a': 2, 'b': 1}", "{'a': 1, 'b': 1} {'a': 2, 'b': 1}", "{'a': 1, 'b': 1} {'a': 1, 'b': 1}"], 0,
        "One counts rows, the other counts non-missing values.",
        "size() counts rows in each group (COUNT(*)); count() counts non-NaN values in the column (COUNT(v)). Group a has 2 rows but only 1 non-missing v.",
        diagram="""
g   v       size()  count()
a   1   \\
a   NaN /    2        1
b   3        1        1""",
        analogy="SQL: COUNT(*) vs COUNT(v).",
        topic="groupby-advanced", level=2),
    out("""import pandas as pd
df = pd.DataFrame({"g": ["a", "a", "b"], "v": [1, 3, 5]})
print(df.groupby("g")["v"].transform("mean").tolist(), df.groupby("g")["v"].agg("mean").tolist())""",
        ["[2.0, 2.0, 5.0] [2.0, 5.0]", "[2.0, 5.0] [2.0, 2.0, 5.0]", "[2.0, 2.0, 5.0] [2.0, 2.0, 5.0]", "[2.0, 5.0] [2.0, 5.0]"], 0,
        "One returns a value per group, the other a value per original row.",
        "agg reduces each group to one row (2 results). transform broadcasts the group's result back onto every original row (3 results), aligned with df.",
        diagram="""
g  v     agg('mean')   transform('mean')
a  1  \\                     2.0
a  3  /  a -> 2.0           2.0
b  5     b -> 5.0           5.0""",
        topic="groupby-advanced", level=2),
    out("""import pandas as pd
df = pd.DataFrame({"g": ["a", "a", "b"], "v": [1, 3, 5]})
df["share"] = df["v"] / df.groupby("g")["v"].transform("sum")
print(df["share"].tolist())""",
        ["[0.25, 0.75, 1.0]", "[0.1111111111111111, 0.3333333333333333, 0.5555555555555556]", "ValueError", "[nan, nan, nan]"], 0,
        "transform keeps the original shape, so you can divide row by row.",
        "transform('sum') gives each row its group's total (4, 4, 5), so share = 1/4, 3/4, 5/5. Using agg here would misalign.",
        topic="groupby-advanced", level=3),
    out("""import pandas as pd
import numpy as np
df = pd.DataFrame({"g": ["a", "a", "b", "b"], "v": [1, np.nan, np.nan, 7]})
df["v"] = df["v"].fillna(df.groupby("g")["v"].transform("mean"))
print(df["v"].tolist())""",
        ["[1.0, 1.0, 7.0, 7.0]", "[1.0, 4.0, 4.0, 7.0]", "[1.0, nan, nan, 7.0]", "[1.0, 0.0, 0.0, 7.0]"], 0,
        "Fill each missing value with the mean of its own group.",
        "transform('mean') gives a per-row group mean (a: 1, b: 7), and fillna uses it aligned by index. Group-wise imputation is common for features like 'price by category'.",
        topic="groupby-advanced", level=3),
    out("""import pandas as pd
df = pd.DataFrame({"g": ["a", "a", "b"], "v": [1, 3, 5]})
print(df.groupby("g")["v"].cumsum().tolist(), df.groupby("g").cumcount().tolist())""",
        ["[1, 4, 5] [0, 1, 0]", "[1, 4, 9] [0, 1, 2]", "[4, 4, 5] [1, 2, 1]", "[1, 4, 5] [1, 2, 1]"], 0,
        "Cumulative functions restart in each group.",
        "cumsum runs within each group (1, 1+3, then 5 for b). cumcount numbers rows within the group starting at 0.",
        analogy="SQL window functions: SUM(v) OVER (PARTITION BY g ORDER BY ...), ROW_NUMBER() - 1.",
        topic="groupby-advanced", level=3),
    out("""import pandas as pd
df = pd.DataFrame({"g": ["a", "a", "b"], "v": [1, 3, 5]})
print(df.groupby("g")["v"].shift(1).tolist())""",
        ["[nan, 1.0, nan]", "[nan, 1.0, 3.0]", "[3.0, nan, nan]", "[1.0, 3.0, 5.0]"], 0,
        "shift moves values down by one, but not across group borders.",
        "Within group a, 3's previous value is 1; the first row of each group has nothing before it, so NaN. This is the safe way to build 'previous value' features (SQL LAG).",
        topic="groupby-advanced", level=3),
    out("""import pandas as pd
df = pd.DataFrame({"g": ["a", None, "a"], "v": [1, 2, 3]})
print(df.groupby("g")["v"].sum().to_dict(), df.groupby("g", dropna=False)["v"].sum().sum())""",
        ["{'a': 4} 6", "{'a': 4, None: 2} 6", "{'a': 4} 4", "{'a': 6} 6"], 0,
        "By default rows with a missing group key are dropped.",
        "groupby drops rows whose key is NaN/None (dropna=True), silently losing value 2. dropna=False keeps a NaN group, so the total is 6 again.",
        topic="groupby-advanced", level=3),
    out("""import pandas as pd
df = pd.DataFrame({"g": ["a", "a", "b"], "v": [1, 3, 5]})
r = df.groupby("g")["v"].apply(lambda s: s - s.mean())
print(r.tolist())""",
        ["[-1.0, 1.0, 0.0]", "[2.0, 5.0]", "[-1.0, 1.0]", "TypeError"], 0,
        "apply can return a whole Series per group, not just one value.",
        "Here each group returns a same-length Series (centred values), so apply behaves like transform. apply is the flexible but slowest option; prefer transform when the output is row-shaped.",
        topic="groupby-advanced", level=3),
    mcq("Which groupby method should you use to add a column 'customer_total' to every order row?",
        ["transform",
         "agg",
         "cumcount",
         "filter"], 0,
        "The result must have one value per ORIGINAL row.",
        "transform returns an object indexed like the original rows, so it can be assigned straight back as a column. agg returns one row per customer. cumcount also gives one value per row, but it numbers the rows instead of adding them up.",
        topic="groupby-advanced", level=2),
    out("""import pandas as pd
df = pd.DataFrame({"g": ["a", "a", "b", "b", "b"], "v": [5, 9, 1, 8, 4]})
top = df.sort_values("v", ascending=False).groupby("g").head(1)
print(top["v"].tolist(), df.loc[df.groupby("g")["v"].idxmax(), "v"].tolist())""",
        ["[9, 8] [9, 8]", "[9, 8] [5, 1]", "[8, 9] [9, 8]", "[9] [9, 8]"], 0,
        "Two ways to get the top row of each group.",
        "Sorting then head(1) per group keeps the largest v of each group in sorted order (9 then 8). idxmax returns the index label of each group's max, which loc then fetches.",
        topic="groupby-advanced", level=4),
    out("""import pandas as pd
df = pd.DataFrame({"g": pd.Categorical(["a", "a"], categories=["a", "b"]), "v": [1, 2]})
print(df.groupby("g", observed=False)["v"].sum().to_dict(), df.groupby("g", observed=True)["v"].sum().to_dict())""",
        ["{'a': 3, 'b': 0} {'a': 3}", "{'a': 3} {'a': 3}", "{'a': 3} {'a': 3, 'b': 0}", "{'a': 3, 'b': nan} {'a': 3}"], 0,
        "With a categorical key, unused categories can still appear as groups.",
        "observed=False includes every declared category, even empty ones (sum of nothing = 0). observed=True shows only groups that actually occur; it will become the default in a future pandas release.",
        topic="groupby-advanced", level=4),
    out("""import pandas as pd
df = pd.DataFrame({"g": ["a", "b"], "v": [1, 2]})
print(df.groupby("g")["v"].sum(min_count=1).tolist(), df[df.v > 5].groupby("g")["v"].sum().tolist())""",
        ["[1, 2] []", "[1, 2] [0]", "[1.0, 2.0] []", "[1, 2] [0, 0]"], 0,
        "An empty frame has no groups at all.",
        "Each group has one value, so min_count=1 is satisfied. After filtering out every row there are no keys left, so the result is empty, not zeros.",
        topic="groupby-advanced", level=4),
    mcq("Why is `df.groupby('g').apply(f)` often much slower than `agg`/`transform` with built-in names like 'sum'?",
        ["apply calls a Python function once per group; 'sum' runs compiled code",
         "apply sorts the whole DataFrame for each group; 'sum' sorts it once",
         "apply runs on a single thread; 'sum' runs on all the CPU cores",
         "apply writes each group to disk; 'sum' keeps the groups in memory"], 0,
        "Picture a million tiny groups. What has to happen for each one?",
        "String aggregations ('sum', 'mean', 'size') run in one compiled pass over all groups. apply builds a sub-DataFrame per group, calls Python, then guesses whether to concat, broadcast or reduce. With millions of small groups the per-group overhead dominates.",
        topic="groupby-advanced", level=4),

    # ------------------------------------------------------------------ merge
    mcq("Which pandas function is the closest match to a SQL JOIN?",
        ["pd.merge",
         "pd.concat",
         "df.groupby",
         "df.pivot"], 0,
        "Combine two tables on a matching key.",
        "merge matches rows on key columns, with how='inner'/'left'/'right'/'outer' like the SQL join types. concat just stacks tables.",
        topic="merge", level=1),
    out("""import pandas as pd
users = pd.DataFrame({"uid": [1, 2, 3], "name": ["Ann", "Bob", "Cy"]})
orders = pd.DataFrame({"uid": [1, 1, 3], "amt": [10, 20, 5]})
print(len(users.merge(orders, on="uid")), len(users.merge(orders, on="uid", how="left")))""",
        ["3 4", "3 3", "4 4", "2 3"], 0,
        "Inner keeps only matches; left keeps every user.",
        "Inner: Ann matches 2 orders, Cy 1, Bob none -> 3 rows. Left join also keeps Bob with NaN amt -> 4 rows.",
        diagram="""
users  orders     inner        left
1 Ann  1 10       Ann 10       Ann 10
2 Bob  1 20       Ann 20       Ann 20
3 Cy   3  5       Cy   5       Bob NaN
                               Cy   5""",
        topic="merge", level=1),
    tf("The default `how` for `pd.merge` is 'inner'.", True,
        "Same default as a plain SQL JOIN.",
        "merge defaults to an inner join: only keys present in both tables survive. Pass how='left' to keep every row of the left table.",
        topic="merge", level=1),
    out("""import pandas as pd
a = pd.DataFrame({"k": [1, 1, 2], "x": ["a", "b", "c"]})
b = pd.DataFrame({"k": [1, 1, 3], "y": ["p", "q", "r"]})
print(len(a.merge(b, on="k")), len(a.merge(b, on="k", how="outer")))""",
        ["4 6", "2 4", "4 4", "2 5"], 0,
        "Duplicate keys on BOTH sides multiply: every match pairs with every match.",
        "Key 1 appears twice on each side -> 2 x 2 = 4 rows. Outer adds the unmatched k=2 and k=3 rows -> 6. This is how merges 'blow up' row counts.",
        diagram="""
left k=1: a, b      right k=1: p, q
              a-p   a-q
              b-p   b-q     -> 4 rows for one key
duplicate keys on both sides multiply rows""",
        topic="merge", level=2),
    out("""import pandas as pd
a = pd.DataFrame({"id": [1, 2], "v": [10, 20]})
b = pd.DataFrame({"id": [1, 2], "v": [30, 40]})
print(a.merge(b, on="id").columns.tolist())""",
        ["['id', 'v_x', 'v_y']", "['id', 'v', 'v']", "['id', 'v']", "ValueError"], 0,
        "Two non-key columns share a name.",
        "Overlapping non-key columns get suffixes _x (left) and _y (right). Use suffixes=('_old', '_new') for clearer names.",
        topic="merge", level=2),
    out("""import pandas as pd
a = pd.DataFrame({"user_id": [1, 2], "v": [10, 20]})
b = pd.DataFrame({"uid": [2, 3], "w": [5, 6]})
r = a.merge(b, left_on="user_id", right_on="uid")
print(r.columns.tolist(), len(r))""",
        ["['user_id', 'v', 'uid', 'w'] 1", "['user_id', 'v', 'w'] 1", "['uid', 'v', 'w'] 2", "KeyError"], 0,
        "Different key names on each side keep both key columns.",
        "left_on/right_on join columns with different names; both columns stay in the result. Only id 2 matches.",
        topic="merge", level=2),
    out("""import pandas as pd
a = pd.DataFrame({"k": [1, 2]})
b = pd.DataFrame({"k": [2, 3]})
r = a.merge(b, on="k", how="outer", indicator=True)
print(r["_merge"].astype(str).tolist())""",
        ["['left_only', 'both', 'right_only']", "['both', 'left_only', 'right_only']", "[True, True, True]", "['left', 'both', 'right']"], 0,
        "indicator adds a column saying where each row came from.",
        "Key 1 only exists on the left, 2 in both, 3 only on the right. indicator=True is great for auditing joins.",
        topic="merge", level=3),
    out("""import pandas as pd
a = pd.DataFrame({"k": [1, 2], "x": [1, 2]})
b = pd.DataFrame({"k": [1, 1], "y": [3, 4]})
try:
    a.merge(b, on="k", validate="one_to_one")
except Exception as e:
    print(type(e).__name__)""",
        ["MergeError", "ValueError", "KeyError", "(nothing is printed)"], 0,
        "validate checks your assumption about key uniqueness.",
        "validate='one_to_one' requires unique keys on both sides; b has k=1 twice, so merge raises MergeError instead of silently duplicating rows.",
        topic="merge", level=3),
    out("""import pandas as pd
a = pd.DataFrame({"k": [1, 2]})
b = pd.DataFrame({"k": ["1", "2"]})
print(a.merge(b, on="k"))""",
        ["ValueError", "   k\n0  1\n1  2", "Empty DataFrame\nColumns: [k]\nIndex: []", "TypeError"], 0,
        "int keys vs string keys.",
        "pandas refuses to merge an int64 key with an object (string) key and raises ValueError ('You are trying to merge on int64 and object columns'). Convert types first.",
        topic="merge", level=3),
    out("""import pandas as pd
users = pd.DataFrame({"uid": [1, 2], "name": ["Ann", "Bob"]})
orders = pd.DataFrame({"uid": [1], "amt": [10]})
r = users.merge(orders, on="uid", how="left")
print(r["amt"].dtype, r["amt"].isna().sum())""",
        ["float64 1", "int64 0", "int64 1", "object 1"], 0,
        "Bob has no order. What fills his amt?",
        "Unmatched left rows get NaN in the right table's columns, which upcasts an int column to float64. Count NaNs after a left join to see how many rows found no match.",
        topic="merge", level=2),
    out("""import pandas as pd
left = pd.DataFrame({"v": [1, 2]}, index=["a", "b"])
right = pd.DataFrame({"w": [3]}, index=["b"])
print(left.join(right)["w"].tolist())""",
        ["[nan, 3.0]", "[3]", "[3.0, nan]", "KeyError"], 0,
        "join matches on the index, and is a left join by default.",
        "df.join aligns on the index with how='left', so row a has no w (NaN) and b gets 3.",
        topic="merge", level=2),
    mcq("You merge 1,000 orders with a products table on product_id and get 1,350 rows. What is the most likely cause?",
        ["Some product_ids appear more than once in products",
         "Some product_ids in orders are missing from products",
         "Some orders have NaN as their product_id",
         "Some products have never been ordered by anyone"], 0,
        "A left join never invents orders, it can only repeat them. When does it repeat one?",
        "When the right-hand key is duplicated, each matching order is repeated once per duplicate. An id with no match, or a product nobody ordered, can't multiply the orders. Check products['product_id'].is_unique, or pass validate='many_to_one' to fail fast.",
        topic="merge", level=3),
    out("""import pandas as pd
a = pd.DataFrame({"k": [1, None], "x": [1, 2]})
b = pd.DataFrame({"k": [None, 1], "y": [3, 4]})
print(len(a.merge(b, on="k")))""",
        ["2", "1", "0", "4"], 0,
        "Unlike SQL, pandas treats missing keys as equal to each other.",
        "In SQL, NULL never equals NULL in a join, so you'd get 1 row. pandas matches NaN keys with NaN keys, giving 2 rows. Drop missing keys before merging if you want SQL behaviour.",
        topic="merge", level=4),
    out("""import pandas as pd
trades = pd.DataFrame({"t": [2, 5, 9], "qty": [1, 2, 3]})
quotes = pd.DataFrame({"t": [1, 4, 8], "px": [10, 11, 12]})
print(pd.merge_asof(trades, quotes, on="t")["px"].tolist())""",
        ["[10, 11, 12]", "[11, 12, 12]", "[10, 10, 11]", "[nan, 11.0, nan]"], 0,
        "merge_asof matches each row to the most recent earlier key.",
        "For each trade time it takes the last quote at or before it: t=2 -> 1 (10), t=5 -> 4 (11), t=9 -> 8 (12). Both sides must be sorted on the key. Used for point-in-time features without future leakage.",
        diagram="""
quotes: t=1 (10)    t=4 (11)        t=8 (12)
trades:    t=2 -/      t=5 -/          t=9 -/
           -> 10       -> 11           -> 12
(always look backward, never forward)""",
        topic="merge", level=4),

    # ------------------------------------------------------------------ concat
    out("""import pandas as pd
a = pd.DataFrame({"x": [1, 2]})
b = pd.DataFrame({"x": [3]})
r = pd.concat([a, b])
print(r["x"].tolist(), r.index.tolist())""",
        ["[1, 2, 3] [0, 1, 0]", "[1, 2, 3] [0, 1, 2]", "[4, 2] [0, 1]", "[1, 2, 3] [1, 2, 3]"], 0,
        "concat stacks rows and keeps each piece's original index.",
        "Rows are stacked a then b; the index labels are kept as they were, so 0 appears twice. Use ignore_index=True for a fresh 0..n-1.",
        analogy="SQL: UNION ALL.",
        topic="concat", level=1),
    out("""import pandas as pd
a = pd.DataFrame({"x": [1, 2]})
b = pd.DataFrame({"x": [3]})
print(pd.concat([a, b], ignore_index=True).index.tolist())""",
        ["[0, 1, 2]", "[0, 1, 0]", "[1, 2, 3]", "[0, 0, 1]"], 0,
        "ignore_index throws away the old labels.",
        "ignore_index=True renumbers the stacked rows 0, 1, 2.",
        topic="concat", level=1),
    out("""import pandas as pd
a = pd.DataFrame({"x": [1], "y": [2]})
b = pd.DataFrame({"x": [3], "z": [4]})
r = pd.concat([a, b], ignore_index=True)
print(r.columns.tolist(), r.isna().sum().sum())""",
        ["['x', 'y', 'z'] 2", "['x'] 0", "ValueError", "['x', 'y', 'x', 'z'] 0"], 0,
        "Columns are matched by name; missing ones are filled.",
        "concat takes the union of columns (outer join on columns). a has no z and b has no y, so 2 cells are NaN. join='inner' would keep only x.",
        topic="concat", level=2),
    out("""import pandas as pd
a = pd.DataFrame({"x": [1, 2]})
b = pd.DataFrame({"y": [3, 4]})
print(pd.concat([a, b], axis=1).shape)""",
        ["(2, 2)", "(4, 2)", "(4, 1)", "(2, 1)"], 0,
        "axis=1 places frames side by side.",
        "axis=1 aligns rows on the index and puts the columns next to each other: 2 rows, 2 columns.",
        diagram="""
axis=0 (default)        axis=1
  x    y                x  y
  1   NaN               1  3
  2   NaN               2  4
 NaN   3
 NaN   4""",
        topic="concat", level=2),
    out("""import pandas as pd
a = pd.DataFrame({"x": [1, 2]}, index=[0, 1])
b = pd.DataFrame({"y": [3, 4]}, index=[1, 2])
print(pd.concat([a, b], axis=1).shape)""",
        ["(3, 2)", "(2, 2)", "(4, 2)", "ValueError"], 0,
        "Side-by-side concat aligns on index labels, not positions.",
        "The union of the indexes is 0, 1, 2, so the result has 3 rows with NaNs where a frame has no row. A common bug when the two parts were filtered differently.",
        topic="concat", level=3),
    tf("Appending rows one at a time with `df = pd.concat([df, new_row])` inside a loop is an efficient way to build a large DataFrame.", False,
        "Each concat copies everything so far.",
        "Every concat builds a brand-new frame, so a loop of n appends costs O(n^2). Collect rows in a Python list (of dicts) and build one DataFrame at the end.",
        analogy="Like rebuilding a whole array every time you push one element.",
        topic="concat", level=3),
    out("""import pandas as pd
a = pd.DataFrame({"v": [1]})
b = pd.DataFrame({"v": [2]})
r = pd.concat([a, b], keys=["jan", "feb"])
print(r.index.tolist())""",
        ["[('jan', 0), ('feb', 0)]", "['jan', 'feb']", "[0, 0]", "[0, 1]"], 0,
        "keys adds an outer index level saying which piece each row came from.",
        "keys=['jan', 'feb'] builds a MultiIndex (source, original label), handy for tracking which file a row came from.",
        topic="concat", level=3),
    fill("To stack two DataFrames vertically and renumber the rows 0..n-1, call `pd.concat([a, b], ____=True)`.",
        "ignore_index",
        "Ignore the old labels.",
        "ignore_index=True discards the original index labels and creates a new RangeIndex.",
        topic="concat", level=2),

    # ------------------------------------------------------------------ reshape
    mcq("What does `melt` do?",
        ["Turns wide data into long data: columns become rows",
         "Turns long data into wide data: rows become columns",
         "Joins two DataFrames: rows are matched on a key",
         "Drops repeated data: only the first copy is kept"], 0,
        "Picture a table with columns q1, q2, q3 being 'melted down'.",
        "melt unpivots: columns like q1, q2, q3 (one column per measurement) become rows (one row per measurement), with a 'variable' column holding the old column name and a 'value' column holding the number. pivot goes the other way.",
        topic="reshape", level=1),
    out("""import pandas as pd
w = pd.DataFrame({"id": [1, 2], "q1": [5, 6], "q2": [7, 8]})
print(w.melt(id_vars="id"))""",
        ["   id variable  value\n0   1       q1      5\n1   2       q1      6\n2   1       q2      7\n3   2       q2      8",
         "   id variable  value\n0   1       q1      5\n1   1       q2      7\n2   2       q1      6\n3   2       q2      8",
         "   id  q1  q2\n0   1   5   7\n1   2   6   8",
         "   variable  value\n0       q1      5\n1       q1      6\n2       q2      7\n3       q2      8"], 0,
        "melt goes column by column: all of q1, then all of q2.",
        "id_vars stays as an identifier; every other column is unpivoted into (variable, value) rows, in column order.",
        diagram="""
wide:  id q1 q2        long:  id variable value
        1  5  7   ->           1   q1      5
        2  6  8                2   q1      6
                               1   q2      7
                               2   q2      8""",
        topic="reshape", level=2),
    out("""import pandas as pd
long = pd.DataFrame({"day": ["mon", "mon", "tue"], "city": ["P", "G", "P"], "t": [30, 28, 31]})
w = long.pivot(index="day", columns="city", values="t")
print(w.shape, w.loc["tue", "G"])""",
        ["(2, 2) nan", "(3, 3) nan", "(2, 2) 0", "KeyError"], 0,
        "pivot spreads one column's values into new columns.",
        "pivot makes one row per day and one column per city. Tuesday has no G reading, so that cell is NaN.",
        topic="reshape", level=2),
    out("""import pandas as pd
p = pd.DataFrame({"d": ["x", "x", "y"], "c": ["m", "m", "n"], "v": [1, 2, 3]})
p.pivot(index="d", columns="c", values="v")""",
        ["ValueError", "KeyError", "TypeError", "(nothing is printed)"], 0,
        "Two rows land in the same (x, m) cell.",
        "pivot can only reshape, not aggregate. Duplicate (index, column) pairs raise ValueError ('Index contains duplicate entries'). Use pivot_table with an aggfunc.",
        topic="reshape", level=3),
    out("""import pandas as pd
p = pd.DataFrame({"d": ["x", "x", "y"], "c": ["m", "m", "n"], "v": [1, 2, 3]})
print(p.pivot_table(index="d", columns="c", values="v").loc["x", "m"])""",
        ["1.5", "3", "1", "ValueError"], 0,
        "pivot_table aggregates duplicates, and its default aggfunc is...?",
        "pivot_table's default aggfunc is 'mean', so the two values 1 and 2 in (x, m) become 1.5. Pass aggfunc='sum' for 3.",
        topic="reshape", level=3),
    out("""import pandas as pd
p = pd.DataFrame({"d": ["x", "x", "y"], "c": ["m", "n", "n"], "v": [1, 2, 3]})
t = p.pivot_table(index="d", columns="c", values="v", aggfunc="sum", fill_value=0, margins=True)
print(t.loc["All", "All"], t.loc["y", "m"])""",
        ["6 0", "6 nan", "3 0", "KeyError"], 0,
        "margins adds totals; fill_value replaces empty cells.",
        "margins=True adds an 'All' row and column with grand totals (1 + 2 + 3 = 6). The empty (y, m) cell is filled with 0.",
        topic="reshape", level=3),
    out("""import pandas as pd
df = pd.DataFrame({"sex": ["M", "F", "F", "M"], "smoker": ["y", "n", "y", "y"]})
print(pd.crosstab(df["sex"], df["smoker"]).loc["M", "y"])""",
        ["2", "1", "0", "4"], 0,
        "crosstab counts how often each pair of values occurs.",
        "crosstab builds a frequency table: M and y occurs twice.",
        topic="reshape", level=2),
    mcq("A plotting library or model needs 'long' (tidy) data: one row per observation. You have columns jan, feb, mar of sales per store. Which call fixes it?",
        ["df.melt(id_vars=\"store\", var_name=\"month\", value_name=\"sales\")",
         "df.melt(id_vars=\"month\", var_name=\"store\", value_name=\"sales\")",
         "df.pivot(index=\"store\", columns=\"month\", values=\"sales\")",
         "pd.concat([df[\"jan\"], df[\"feb\"], df[\"mar\"]], axis=1)"], 0,
        "Which column should stay as it is, and what do the headers jan, feb, mar stand for?",
        "id_vars names the column that stays (store); melt turns the month columns into (month, sales) rows, and var_name/value_name set the new column names. There is no 'month' column to keep yet, so id_vars=\"month\" raises KeyError. pivot goes the other way (long -> wide).",
        topic="reshape", level=2),
    out("""import pandas as pd
s = pd.DataFrame({"d": ["x", "y"], "m": [1, 2], "n": [3, 4]}).set_index("d").stack()
print(s.index.tolist(), s.tolist())""",
        ["[('x', 'm'), ('x', 'n'), ('y', 'm'), ('y', 'n')] [1, 3, 2, 4]", "[('x', 'm'), ('y', 'm'), ('x', 'n'), ('y', 'n')] [1, 2, 3, 4]", "['x', 'y'] [1, 2]", "['m', 'n'] [1, 3]"], 0,
        "stack moves the columns into the innermost index level, row by row.",
        "stack walks each row and pushes its columns into the index, giving (row, column) tuples: x-m, x-n, y-m, y-n. unstack is the inverse.",
        topic="reshape", level=4),
    tf("`pivot_table(..., aggfunc='sum')` and `groupby([a, b])[v].sum().unstack()` produce the same table.", True,
        "pivot_table is built on groupby.",
        "pivot_table groups by the index and columns keys, aggregates, then unstacks the column key. Both give the same numbers (pivot_table can add fill_value and margins conveniently).",
        topic="reshape", level=4),

    # ------------------------------------------------------------------ binning
    out("""import pandas as pd
ages = pd.Series([5, 25, 70])
print(pd.cut(ages, bins=[0, 18, 60, 100], labels=["kid", "adult", "senior"]).tolist())""",
        ["['kid', 'adult', 'senior']", "[0, 1, 2]", "['kid', 'kid', 'adult']", "[18, 60, 100]"], 0,
        "cut puts each value into the bin whose edges surround it.",
        "5 falls in (0, 18] -> kid, 25 in (18, 60] -> adult, 70 in (60, 100] -> senior.",
        topic="binning", level=1),
    mcq("What is the difference between `pd.cut` and `pd.qcut`?",
        ["cut splits the value range; qcut splits the rows into equal-sized groups",
         "cut splits the rows into equal-sized groups; qcut splits the value range",
         "cut gives numbered bins without edges; qcut gives bins with edges",
         "cut leaves outliers out of every bin; qcut puts them in the end bins"], 0,
        "Which of the two has to look at how the values are distributed?",
        "cut uses fixed edges on the value RANGE (equal-width or the ones you give). qcut uses quantiles (the q) of the DATA, so each bin has about the same number of rows, e.g. quartiles.",
        topic="binning", level=2),
    out("""import pandas as pd
c = pd.cut(pd.Series([0, 5, 10]), bins=[0, 5, 10])
print(c.isna().tolist(), c.cat.codes.tolist())""",
        ["[True, False, False] [-1, 0, 1]", "[False, False, False] [0, 0, 1]", "[False, False, True] [0, 1, -1]", "[False, False, False] [0, 1, 1]"], 0,
        "Bins are (left, right]: the left edge is excluded.",
        "By default bins are right-closed, so 0 is not inside (0, 5] and becomes NaN. 5 falls in (0, 5]. Use include_lowest=True or right=False to change it.",
        diagram="""
bins=[0, 5, 10]  ->  (0, 5]   (5, 10]
                     ^ open    ^ closed
value 0  -> outside every bin -> NaN (code -1)
value 5  -> (0, 5]   value 10 -> (5, 10]""",
        topic="binning", level=3),
    out("""import pandas as pd
s = pd.Series([1, 2, 3, 4, 5, 6, 7, 100])
print(pd.qcut(s, 4, labels=False).tolist())""",
        ["[0, 0, 1, 1, 2, 2, 3, 3]", "[0, 0, 0, 0, 0, 0, 0, 3]", "[0, 1, 2, 3, 0, 1, 2, 3]", "[1, 1, 2, 2, 3, 3, 4, 4]"], 0,
        "Quantile bins have equal counts no matter how extreme a value is.",
        "qcut(4) puts 2 of the 8 values in each quartile, so the outlier 100 only affects the last bin. Equal-width cut(4) would put 7 values in the first bin.",
        diagram="""
values: 1 2 | 3 4 | 5 6 | 7 100
qcut:   q0    q1    q2    q3     (equal counts)
cut:    |1..25|25..50|50..75|75..100|
         7 vals  0      0     1     (equal widths)""",
        topic="binning", level=2),
    out("""import pandas as pd
s = pd.Series([1, 2, 3, 4, 5, 6, 7, 100])
print(pd.cut(s, 4, labels=False).value_counts().sort_index().tolist())""",
        ["[7, 1]", "[2, 2, 2, 2]", "[7, 0, 0, 1]", "[4, 4]"], 0,
        "Equal-width bins over 1..100: where do most values fall?",
        "cut(4) makes 4 bins of width ~25. Seven values land in the first bin and one in the last; value_counts omits the two empty bins.",
        topic="binning", level=3),
    out("""import pandas as pd
s = pd.Series([1, 1, 1, 1, 2])
print(pd.qcut(s, 4))""",
        ["ValueError", "TypeError", "0    (0.999, 1.0]\n1    (0.999, 1.0]\n2    (0.999, 1.0]\n3    (0.999, 1.0]\n4    (1.0, 2.0]\ndtype: category", "IndexError"], 0,
        "Several quartile edges are the same number.",
        "The quartiles are 1, 1, 1, 1, 2, so bin edges repeat and qcut raises ValueError ('Bin edges must be unique'). Pass duplicates='drop' or use rank first.",
        topic="binning", level=4),
    out("""import pandas as pd
c = pd.cut(pd.Series([5, 25]), bins=[0, 18, 60], labels=["kid", "adult"])
print(c.dtype, c.cat.codes.tolist())""",
        ["category [0, 1]", "object [0, 1]", "category ['kid', 'adult']", "int64 [0, 1]"], 0,
        "cut returns an ordered categorical.",
        "The result has category dtype with ordered categories kid < adult; the codes are the bin numbers.",
        topic="binning", level=3),
    mcq("You bin 'income' into quartiles with `pd.qcut` on the full dataset, then split into train and test. What is wrong?",
        ["The quartile edges were computed with test rows included",
         "The quartile edges should come from the test rows only",
         "The quartiles hide the order of the incomes from the model",
         "The quartiles need equal numbers of train and test rows"], 0,
        "Where did the edges come from?",
        "Bin edges are learned statistics, so edges computed on all rows leak test information into the features. Compute them on the training set (pd.qcut(train, 4, retbins=True)) and apply the same edges to the test set with pd.cut(test, bins=edges).",
        topic="binning", level=4),

    # ------------------------------------------------------------------ datetime
    out("""import pandas as pd
d = pd.to_datetime(pd.Series(["2024-03-15", "2024-12-01"]))
print(d.dt.year.tolist(), d.dt.month.tolist(), d.dt.day_name().tolist())""",
        ["[2024, 2024] [3, 12] ['Friday', 'Sunday']", "[2024, 2024] [3, 12] ['Fri', 'Sun']", "[2024, 2024] [15, 1] ['Friday', 'Sunday']", "AttributeError"], 0,
        "The .dt accessor exposes date parts.",
        ".dt.year, .dt.month and .dt.day_name() pull parts out of each date. 15 March 2024 was a Friday; 1 December 2024 was a Sunday.",
        topic="datetime", level=1),
    tf("You can only use `.dt.year` on a column after it has been converted to a datetime dtype.", True,
        "A string '2024-03-15' has no year attribute.",
        "On an object (string) column, .dt raises AttributeError ('Can only use .dt accessor with datetimelike values'). Convert with pd.to_datetime first.",
        topic="datetime", level=1),
    out("""import pandas as pd
d = pd.to_datetime(pd.Series(["2024-01-31"]))
print((d + pd.Timedelta(days=1)).dt.strftime("%Y-%m-%d").tolist(), (d + pd.DateOffset(months=1)).dt.strftime("%Y-%m-%d").tolist())""",
        ["['2024-02-01'] ['2024-02-29']", "['2024-02-01'] ['2024-03-02']", "['2024-02-01'] ['2024-02-31']", "['2024-01-32'] ['2024-02-29']"], 0,
        "Timedelta is a fixed length of time; DateOffset follows calendar rules.",
        "Adding 1 day gives 1 Feb. Adding one calendar month to 31 Jan clips to the last day of February 2024 (a leap year): 29 Feb.",
        topic="datetime", level=3),
    out("""import pandas as pd
s = pd.Series(range(6), index=pd.date_range("2024-01-01", periods=6, freq="D"))
print(s.resample("2D").sum().tolist())""",
        ["[1, 5, 9]", "[0, 1, 2, 3, 4, 5]", "[3, 12]", "[1, 9]"], 0,
        "resample groups consecutive time windows, like groupby on time.",
        "2-day buckets: (0+1), (2+3), (4+5) = 1, 5, 9.",
        analogy="Like GROUP BY date_trunc('day', ts) in SQL, but for any window size.",
        topic="datetime", level=2),
    out("""import pandas as pd
idx = pd.to_datetime(["2024-01-10", "2024-01-20", "2024-02-05"])
s = pd.Series([1, 2, 3], index=idx)
print(s.resample("MS").sum().tolist(), s["2024-01"].tolist())""",
        ["[3, 3] [1, 2]", "[1, 2, 3] [1, 2]", "[3, 3] [1]", "KeyError"], 0,
        "'MS' = month start buckets; a partial date string selects a whole month.",
        "January totals 1 + 2 = 3, February 3. On a DatetimeIndex, s['2024-01'] selects every row in January (partial string indexing).",
        topic="datetime", level=2),
    out("""import pandas as pd
s = pd.Series([1, 2, 3, 4, 5])
print(s.rolling(3).mean().tolist())""",
        ["[nan, nan, 2.0, 3.0, 4.0]", "[1.0, 1.5, 2.0, 3.0, 4.0]", "[2.0, 3.0, 4.0]", "[nan, 2.0, 3.0, 4.0, nan]"], 0,
        "A window of 3 needs 3 values before it can produce a result.",
        "rolling(3).mean() averages each value with the two before it; the first two positions have incomplete windows, so NaN (unless min_periods is lowered).",
        diagram="""
values:   1   2   3   4   5
window:  [1   2   3]           -> 2.0
             [2   3   4]       -> 3.0
                 [3   4   5]   -> 4.0
result:  NaN NaN 2.0 3.0 4.0""",
        topic="datetime", level=2),
    out("""import pandas as pd
d = pd.Series(pd.to_datetime(["2024-01-01", "2024-01-03"]))
print(d.diff().dt.days.tolist())""",
        ["[nan, 2.0]", "[0, 2]", "[2.0, nan]", "[nan, 3.0]"], 0,
        "diff subtracts the previous row; the first row has none.",
        "diff gives Timedeltas [NaT, 2 days]; .dt.days turns them into numbers, with NaN for the missing first value.",
        topic="datetime", level=3),
    out("""import pandas as pd
t = pd.Timestamp("2024-03-10 12:00", tz="UTC")
print(t.tz_convert("Asia/Kolkata").strftime("%H:%M"))""",
        ["17:30", "12:00", "06:30", "18:00"], 0,
        "India is UTC+5:30.",
        "tz_convert changes the wall-clock representation of the same instant: 12:00 UTC is 17:30 IST. tz_localize, by contrast, attaches a zone without shifting.",
        topic="datetime", level=3),
    out("""import pandas as pd
a = pd.Timestamp("2024-01-01")
b = pd.Timestamp("2024-01-01", tz="UTC")
print(a < b)""",
        ["TypeError", "True", "False", "ValueError"], 0,
        "Can you compare a time with no zone to a time with a zone?",
        "Comparing tz-naive and tz-aware timestamps raises TypeError: pandas won't guess what zone the naive one is in. Localise or convert everything to UTC first.",
        topic="datetime", level=4),
    out("""import pandas as pd
s = pd.Series([10, 20, 30], index=pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-05"]))
print(s.asfreq("D").isna().sum(), s.resample("D").sum().tolist()[-2:])""",
        ["2 [0, 30]", "0 [20, 30]", "2 [nan, 30]", "3 [0, 30]"], 0,
        "asfreq inserts missing days as NaN; resample-sum of an empty bucket is...?",
        "asfreq('D') adds rows for 3 and 4 Jan with NaN. resample('D').sum() also creates those days, but the sum of an empty bucket is 0, which can hide gaps in time series.",
        topic="datetime", level=4),
    fill("To bucket a time-indexed Series by calendar month and sum each bucket, call `s.____(\"MS\").sum()`.",
        "resample",
        "groupby, but for time windows.",
        "resample('MS') groups rows into month-start buckets.",
        topic="datetime", level=2),

    # ------------------------------------------------------------------ ml-prep
    out("""import pandas as pd
df = pd.DataFrame({"color": ["red", "green", "red"]})
d = pd.get_dummies(df)
print(d.columns.tolist(), d.dtypes.iloc[0])""",
        ["['color_green', 'color_red'] bool", "['color_red', 'color_green'] int64", "['green', 'red'] uint8", "['color'] object"], 0,
        "One column per category, sorted; pandas 2 uses booleans.",
        "get_dummies one-hot encodes: one column per distinct value (sorted), prefixed with the column name. Since pandas 2.0 the columns are bool, not uint8; pass dtype=int if you want 0/1.",
        diagram="""
color      color_green  color_red
red    ->     False        True
green  ->     True         False
red    ->     False        True""",
        topic="ml-prep", level=1),
    mcq("Why do we one-hot encode a categorical column like `city` before giving it to most ML models?",
        ["Codes such as 0, 1, 2 would invent an order between cities",
         "Codes such as 0, 1, 2 would take more memory than 0/1 columns",
         "Codes such as 0, 1, 2 would be read by the model as missing",
         "Codes such as 0, 1, 2 would make every city equally frequent"], 0,
        "Is Pune 'twice' Goa?",
        "Models need numbers, but label codes like Goa=0, Pune=1, Delhi=2 imply Delhi > Pune > Goa and a distance between them. One-hot gives each city its own 0/1 column, so no fake order is created.",
        topic="ml-prep", level=1),
    out("""import pandas as pd
df = pd.DataFrame({"color": ["red", "green", "blue"]})
print(pd.get_dummies(df, drop_first=True).columns.tolist())""",
        ["['color_green', 'color_red']", "['color_blue', 'color_green']", "['color_red', 'color_green']", "['color_blue', 'color_green', 'color_red']"], 0,
        "Categories are sorted; drop_first removes the first one.",
        "Sorted categories are blue, green, red; drop_first drops blue (it's implied when both others are 0). Useful for linear models to avoid perfectly correlated columns.",
        topic="ml-prep", level=2),
    out("""import pandas as pd
train = pd.DataFrame({"c": ["a", "b"]})
test = pd.DataFrame({"c": ["a", "z"]})
print(pd.get_dummies(train).columns.tolist(), pd.get_dummies(test).columns.tolist())""",
        ["['c_a', 'c_b'] ['c_a', 'c_z']", "['c_a', 'c_b'] ['c_a', 'c_b']", "['c_a', 'c_b'] ['c_a', 'c_b', 'c_z']", "ValueError"], 0,
        "get_dummies only knows the values it sees.",
        "Encoding train and test separately gives different columns, so the model's inputs don't line up. Fit an encoder on train (OneHotEncoder(handle_unknown='ignore')) or reindex test columns to train's.",
        topic="ml-prep", level=3),
    mcq("You fill missing ages with `df['age'].fillna(df['age'].mean())` on the FULL dataset and then split into train and test. What's the problem?",
        ["The mean includes test rows, so test information leaks into training",
         "The mean ignores NaN, so it is too high for the training rows",
         "The mean should be computed on the test rows, then used on both",
         "The mean changes after shuffling, so the split must come with a seed"], 0,
        "Which rows does df['age'].mean() use at that point?",
        "Any statistic used for preprocessing (mean, std, bin edges, vocabularies) must be learned from training data only, then applied to test. Split first, or use a scikit-learn Pipeline so this happens automatically.",
        diagram="""
WRONG                         RIGHT
full data -> fit mean         split -> train / test
          -> fill             train -> fit mean
          -> split            mean  -> fill train AND test
(test rows shaped the mean)   (test never seen while fitting)""",
        analogy="Like letting a test suite peek at the expected outputs while the code is being written.",
        topic="ml-prep", level=2),
    out("""import pandas as pd
import numpy as np
df = pd.DataFrame({"age": [20, np.nan, 40, 100]})
train, test = df.iloc[:3].copy(), df.iloc[3:].copy()
m = train["age"].mean()
train["age"] = train["age"].fillna(m)
print(m, df["age"].mean())""",
        ["30.0 53.333333333333336", "53.333333333333336 30.0", "30.0 30.0", "20.0 53.333333333333336"], 0,
        "Which rows contribute to each mean?",
        "The training mean (20, 40) is 30.0. The full-data mean includes the test row 100, giving 53.3: a different value, learned from data the model must not see.",
        topic="ml-prep", level=3),
    tf("`df.iterrows()` is the recommended way to compute a new column from two existing columns.", False,
        "How fast is a Python loop over a million rows?",
        "iterrows creates a Series for every row and loops in Python. Write df['c'] = df['a'] + df['b'] (vectorised), or use np.where / np.select for conditions.",
        topic="ml-prep", level=1),
    out("""import pandas as pd
import numpy as np
df = pd.DataFrame({"score": [35, 65, 90]})
cond = [df["score"] >= 80, df["score"] >= 50]
df["grade"] = np.select(cond, ["A", "B"], default="C")
print(df["grade"].tolist())""",
        ["['C', 'B', 'A']", "['C', 'A', 'A']", "['A', 'B', 'C']", "['C', 'B', 'B']"], 0,
        "np.select picks the FIRST condition that is True for each row.",
        "90 meets >= 80 first -> A; 65 meets only >= 50 -> B; 35 meets none -> default C. It replaces a row-wise if/elif chain with one vectorised call.",
        topic="ml-prep", level=3),
    out("""import pandas as pd
df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
for row in df.itertuples():
    print(row.Index, row.a + row.b)""",
        ["0 4\n1 6", "0 (1, 3)\n1 (2, 4)", "4\n6", "AttributeError"], 0,
        "itertuples yields namedtuples with an Index field plus one field per column.",
        "itertuples gives lightweight namedtuples (much faster than iterrows and dtype-preserving). row.Index is the index label.",
        topic="ml-prep", level=2),
    mcq("A feature `days_since_signup` is built as `(df['signup'].max() - df['signup']).dt.days` on the full dataset before a time-based split. Why is that a leak?",
        ["The latest date comes from the test period",
         "The number of days is too large for a feature",
         "The dates lose their time of day in .dt.days",
         "The earliest sign-ups get the smallest values"], 0,
        "What date is 'today' for a training row?",
        "The reference date (max) comes from the latest rows, which a time-based split puts in the test period, so training rows learn how far the data extends into it. Use a fixed reference date known at training time, or compute relative to each row's own timestamp. .dt.days does drop the time of day, but that loses precision; it isn't a leak.",
        topic="ml-prep", level=4),
    out("""import pandas as pd
df = pd.DataFrame({"y": [0, 0, 0, 1]})
print(df["y"].value_counts(normalize=True)[1], df["y"].mean())""",
        ["0.25 0.25", "1 0.25", "0.25 1", "0.75 0.25"], 0,
        "For a 0/1 column, the mean IS the share of ones.",
        "Only 1 in 4 labels is positive: 25%. A model that always predicts 0 scores 75% accuracy, so check class balance before trusting accuracy.",
        topic="ml-prep", level=2),
    mcq("You need features for a 50-million-row DataFrame. Which ordering is fastest, from fastest to slowest?",
        ["column ops > comprehension over zip > apply(axis=1) > iterrows",
         "column ops > iterrows > apply(axis=1) > comprehension over zip",
         "apply(axis=1) > column ops > comprehension over zip > iterrows",
         "comprehension over zip > column ops > iterrows > apply(axis=1)"], 0,
        "The less Python work per row, the faster.",
        "Vectorised ops run one C loop. A comprehension over zip touches plain Python values. apply(axis=1) and especially iterrows box every row into a Series, adding large per-row overhead.",
        topic="ml-prep", level=3),
    mcq("A colleague's training data has a column `target_mean_by_city` computed with `df.groupby('city')['target'].transform('mean')` on all rows. Validation accuracy is excellent; production accuracy is poor. What happened?",
        ["Each row's feature was computed from its own label",
         "Each row's feature was put on the wrong row by transform",
         "Each row's feature was rounded, so cities got mixed up",
         "Each row's feature was scaled differently per city"], 0,
        "What went into the mean for a city that has a single row?",
        "This is target leakage: the mean contains the row's own label (and the labels of validation rows), so the model learns a shortcut it won't have in production. Target (mean) encoding must be fitted out-of-fold on training data only, excluding the row itself. This is a classic reason for 'too good to be true' validation scores.",
        topic="ml-prep", level=4),
    out("""import pandas as pd
import numpy as np
df = pd.DataFrame({"x": [1.0, 2.0, 3.0, 4.0]})
z = (df["x"] - df["x"].mean()) / df["x"].std()
print(round(z.std(), 3), round(((df["x"] - df["x"].mean()) / df["x"].std(ddof=0)).std(ddof=0), 3))""",
        ["1.0 1.0", "0.866 1.0", "1.0 1.155", "1.155 1.0"], 0,
        "Standardising with a given ddof gives std 1 under that same ddof.",
        "pandas std uses ddof=1; scikit-learn's StandardScaler uses ddof=0. Each version gives std 1 under its own definition, but the z-values themselves differ slightly between the two, which matters when reproducing a pipeline.",
        topic="ml-prep", level=4),

    # ------------------------------------------------------------------ concept round-up (mixed topics)
    fill("To count the missing values in every column, write `df.____().sum()`.",
        "isna",
        "'Is it NA?' for every cell.",
        "df.isna() gives True for each missing cell; .sum() counts the Trues per column. isnull is an alias.",
        topic="missing", level=1),
    tf("In pandas, `None` and `np.nan` are both treated as missing by `isna()`, `dropna()` and `fillna()`.", True,
        "pandas has several missing markers but one way to detect them.",
        "isna/dropna/fillna recognise None, np.nan, pd.NaT and pd.NA. In a numeric column None is converted to NaN on creation.",
        topic="missing", level=1),
    mcq("Which statement about `df.fillna(0)` is true?",
        ["It returns a filled copy and leaves df unchanged",
         "It fills df in place and returns None",
         "It returns a copy without the rows that had NaN",
         "It fills the first column and leaves the others"], 0,
        "What would print(df) show if you ran df.fillna(0) on a line by itself?",
        "fillna returns a filled copy. Write df = df.fillna(0) (or assign one column: df['a'] = df['a'].fillna(0)).",
        topic="missing", level=1),
    mcq("A 'price' column was read as object dtype. What is the most likely cause?",
        ["Some entries contain text, such as '$12' or '1,200'",
         "Some entries are missing, so the column can't be numeric",
         "Some prices have decimals, and others are whole numbers",
         "Some prices are negative, because they are refunds"], 0,
        "Which of these would float() refuse to convert?",
        "If any value can't be parsed as a number, read_csv keeps the whole column as text. Missing values alone, a mix of whole numbers and decimals, or negative numbers still give a numeric column, not object. Find the bad entries with pd.to_numeric(s, errors='coerce').isna().",
        topic="types", level=2),
    tf("`pd.to_numeric(s, errors='coerce')` raises an error if any value can't be parsed.", False,
        "What does 'coerce' mean?",
        "coerce turns unparseable values into NaN silently. errors='raise' (the default) is the one that raises.",
        topic="types", level=1),
    mcq("You want every value in a 'name' column trimmed and lower-cased. Which is idiomatic pandas?",
        ["df[\"name\"] = df[\"name\"].str.strip().str.lower()",
         "df[\"name\"] = df[\"name\"].str.strip().lower()",
         "df[\"name\"] = df[\"name\"].strip().lower()",
         "df[\"name\"] = str(df[\"name\"]).strip().lower()"], 0,
        "Series string methods live under an accessor.",
        "The .str accessor applies a method to every element and skips missing values. Each .str call returns a plain Series, so you need .str again before lower(); without it you get AttributeError. str(df['name']) turns the whole column into one piece of text.",
        topic="strings", level=1),
    fill("To replace every match of a regular expression in a text column, write `s.str.replace(pattern, '', ____=True)`.",
        "regex",
        "Since pandas 2.0 the default treats the pattern literally.",
        "str.replace(..., regex=True) treats the pattern as a regex; the default regex=False replaces the literal text.",
        topic="strings", level=2),
    mcq("In SQL terms, what is `df.groupby('dept').agg(avg_salary=('salary', 'mean'))`?",
        ["SELECT dept, AVG(salary) AS avg_salary FROM df GROUP BY dept",
         "SELECT AVG(salary) FROM df",
         "SELECT dept, salary FROM df ORDER BY dept",
         "SELECT dept, AVG(salary) OVER (PARTITION BY dept) FROM df"], 0,
        "agg reduces each group to one row.",
        "groupby + agg is GROUP BY with aggregate functions; named aggregation is the AS alias. The window-function version (one value per original row) is transform.",
        topic="groupby", level=1),
    tf("`groupby(...).transform('sum')` returns one row per group.", False,
        "transform keeps the original shape.",
        "transform returns one value per ORIGINAL row (the group's result broadcast back). agg is the one that returns one row per group.",
        topic="groupby-advanced", level=2),
    mcq("What does `df.groupby('g')['v'].nunique()` return?",
        ["The number of distinct v values in each group",
         "The number of rows in each group",
         "The number of groups that contain a v value",
         "The list of distinct v values in each group"], 0,
        "If the same v appears twice in a group, does the result change?",
        "nunique counts distinct values per group (SQL COUNT(DISTINCT v)). .unique() would return the arrays of values instead.",
        analogy="SQL: COUNT(DISTINCT v) ... GROUP BY g.",
        topic="groupby", level=2),
    mcq("Which `how` keeps every row from BOTH tables, matched where possible?",
        ["\"outer\"",
         "\"inner\"",
         "\"left\"",
         "\"right\""], 0,
        "Keys found on only one side must survive too, whichever side it is.",
        "how='outer' keeps all keys from both sides and fills NaN where one side has no match (SQL's FULL OUTER JOIN). 'left' and 'right' each protect only one table, and 'inner' keeps only the matches.",
        topic="merge", level=1),
    tf("`df1.join(df2)` joins on the index by default, while `pd.merge(df1, df2)` joins on common column names by default.", True,
        "Two APIs, two defaults.",
        "join is index-based (left join by default); merge uses columns with the same name (inner join by default), unless you pass on=/left_on=/left_index= etc.",
        topic="merge", level=2),
    mcq("Before merging a fact table with a dimension (lookup) table, which `validate=` value encodes 'each fact row must match at most one dimension row'?",
        ['"many_to_one"', '"one_to_many"', '"one_to_one"', '"many_to_many"'], 0,
        "Read the value as left_to_right: which table may repeat a key, and which may not?",
        "The left side is many (facts), the right side is one (lookup). validate='many_to_one' checks that the right-hand keys are unique and raises MergeError otherwise, stopping silent row duplication.",
        topic="merge", level=3),
    mcq("What is the difference between `pd.concat` and `pd.merge`?",
        ["concat stacks frames along an axis; merge matches rows by key values",
         "concat matches rows by key values; merge stacks frames along an axis",
         "concat takes exactly two frames; merge takes a list of any length",
         "concat needs equal column names; merge needs equal numbers of rows"], 0,
        "One is like SQL's UNION ALL, the other like a JOIN.",
        "concat(axis=0) is like UNION ALL; concat(axis=1) glues frames side by side, aligned on index labels. merge is a SQL JOIN on column values. It is concat that takes a list of frames, while merge joins two.",
        topic="concat", level=1),
    tf("`pivot` can handle duplicate (index, column) pairs by averaging them.", False,
        "Which of pivot / pivot_table takes an aggfunc?",
        "pivot only reshapes and raises ValueError on duplicates. pivot_table aggregates them (mean by default).",
        topic="reshape", level=2),
    fill("The function that turns wide columns (q1, q2, q3) into long rows (variable, value) is `df.____(id_vars='id')`.",
        "melt",
        "The opposite of pivot.",
        "melt unpivots wide data into long format.",
        topic="reshape", level=1),
    mcq("You want to turn ages into groups 0-18, 18-60, 60+ for a dashboard. Which function fits?",
        ["pd.cut with a list of edges",
         "pd.qcut with 3 quantiles",
         "pd.cut with bins=3",
         "df.groupby on the age column"], 0,
        "Do the group limits come from you or from the data?",
        "cut with a list uses exactly the edges you choose. cut with bins=3 makes three equal-WIDTH bins from the data's range, and qcut makes groups with the same number of people; neither would land on 18 and 60. groupby('age') makes one group per age.",
        topic="binning", level=1),
    mcq("What is NaT?",
        ["The marker for a missing timestamp",
         "The marker for a time without a zone",
         "The marker for a duration of zero",
         "The marker for the earliest valid date"], 0,
        "Not a ...",
        "NaT (Not a Time) marks a missing datetime or timedelta. isna() detects it, and it propagates through arithmetic like NaN.",
        topic="datetime", level=1),
    tf("`df.resample('W')` works on any DataFrame, even one with a plain RangeIndex and no date column.", False,
        "What would it group by?",
        "resample needs a DatetimeIndex (or on='date_col' pointing to a datetime column). Otherwise it raises TypeError.",
        topic="datetime", level=2),
    mcq("For a time-series model (predict tomorrow's sales), how should you split train and test?",
        ["Train on earlier dates and test on later dates",
         "Train on a random 80% of days and test on the rest",
         "Train on weekdays and test on weekends",
         "Train on later dates and test on earlier dates"], 0,
        "Which rows would exist on the day you make a real prediction?",
        "A random split lets the model train on days after the ones it is tested on, leaking the future. Split chronologically (or use TimeSeriesSplit).",
        topic="ml-prep", level=2),
    tf("For a tree-based model like a random forest, label-encoding a high-cardinality category (one integer per value) can be acceptable, while for linear models one-hot encoding is usually safer.", True,
        "Trees split on thresholds; linear models multiply by a weight.",
        "A linear model would treat code 7 as '7 times' code 1. Trees can carve any integer ranges and are less hurt by arbitrary codes, and one-hot on thousands of values can bloat the feature matrix.",
        topic="ml-prep", level=4),
    mcq("Why does scikit-learn recommend putting imputation and encoding inside a `Pipeline` with cross-validation?",
        ["So each fold fits them on its own training part only",
         "So each fold fits them on its own validation part only",
         "So they are fitted once and reused in every fold",
         "So they are skipped in folds with no missing values"], 0,
        "What would happen if you imputed once before cross-validation?",
        "Preprocessing done once on all data leaks validation statistics into every fold. A Pipeline refits the preprocessing inside each training fold.",
        topic="ml-prep", level=3),

    # ================================================================== round 2: depth (L3/L4)
    # ------------------------------------------------------------------ groupby-advanced
    out("import pandas as pd\ndf = pd.DataFrame({\"g\": [\"a\", \"b\", \"a\", \"c\", \"b\"], \"v\": [1, 2, 3, 4, 5]})\nprint(df.groupby(\"g\").filter(lambda d: len(d) > 1).index.tolist())",
        ["[0, 1, 2, 4]", "['a', 'b']", "[0, 2, 1, 4]", "[0, 1]"], 0,
        "filter returns original rows, not one row per group.",
        "filter keeps or drops whole groups, and the surviving rows come back as they were: original index, original order. Groups a (rows 0, 2) and b (rows 1, 4) have more than one row, c (row 3) is dropped. "
        "['a', 'b'] is what an agg-then-filter would give. [0, 2, 1, 4] assumes the rows get regrouped. "
        "It's SQL's HAVING, but returning the detail rows: 'all orders from customers with 2+ orders'.",
        topic="groupby-advanced", level=3,
        analogy="SELECT * FROM orders WHERE cust IN (SELECT cust FROM orders GROUP BY cust HAVING COUNT(*) > 1)."),
    mcq("You want a new column `spread` on every row: that row's group max minus group min. Which line does it?",
        ["df['spread'] = df.groupby('g')['v'].transform(lambda x: x.max() - x.min())",
         "df['spread'] = df.groupby('g')['v'].agg(lambda x: x.max() - x.min())",
         "df['spread'] = df.groupby('g')['v'].apply(lambda x: x.max() - x.min())",
         "df['spread'] = df.groupby('g')['v'].transform('max') - df['v'].min()"], 0,
        "The result must have one value per ORIGINAL row.",
        "transform calls the function once per group and broadcasts the scalar result back to every row of that group, keeping df's index, so the assignment lines up. agg, and apply with a scalar result, return one row per group, indexed by group key. Assigning that to df aligns group labels ('a', 'b') against row labels (0, 1, ...) and gives all-NaN. Subtracting df['v'].min() uses the minimum of the whole table, not of the group. In SQL terms, the right line is MAX(v) OVER (PARTITION BY g) - MIN(v) OVER (PARTITION BY g).",
        code="import pandas as pd\ndf = pd.DataFrame({\"g\": [\"a\", \"b\", \"a\", \"b\"], \"v\": [1, 10, 4, 30]})",
        diagram="""g   v | max - min | spread
a   1 |   4 - 1   |   3
b  10 |  30 - 10  |  20
a   4 |   4 - 1   |   3
b  30 |  30 - 10  |  20""",
        topic="groupby-advanced", level=3),
    out("import pandas as pd\ndf = pd.DataFrame({\"a\": pd.Categorical([\"x\", \"y\"]), \"b\": pd.Categorical([\"p\", \"q\"]), \"v\": [1, 2]})\nprint(df.groupby([\"a\", \"b\"], observed=False).size().tolist(), df.groupby([\"a\", \"b\"], observed=True).size().tolist())",
        ["[1, 0, 0, 1] [1, 1]", "[1, 1] [1, 1]", "[1, 1] [1, 0, 0, 1]", "[1, 0, 0, 1] [1, 0, 0, 1]"], 0,
        "With observed=False, the result has one row per combination of categories, seen or not.",
        "With categorical keys and observed=False (still the 2.2 default, with a FutureWarning), pandas builds the cartesian product of all categories: 2 x 2 = 4 groups, two of them empty. observed=True keeps only combinations that occur. "
        "With five categorical keys of 100 categories each, observed=False asks for 10^10 groups and can exhaust memory. "
        "Pass observed=True explicitly. pandas 3.0 makes it the default.",
        topic="groupby-advanced", level=4,
        diagram="""a: {x, y}   b: {p, q}
observed=False -> x,p  x,q  y,p  y,q   (all 4)
                   1    0    0    1
observed=True  -> x,p  y,q             (only seen)"""),
    mcq("You want each order's rank within its customer by amount, highest = 1, with ties broken by row order. Which line?",
        ["df.groupby('cust')['amount'].rank(ascending=False, method='first')",
         "df.groupby('cust')['amount'].rank(ascending=True, method='first')",
         "df.groupby('cust')['amount'].rank(ascending=False, method='dense')",
         "df['amount'].rank(ascending=False, method='first')"], 0,
        "Check three things in each line: where the rank restarts, its direction, and what ties get.",
        "groupby(...).rank gives one rank per original row, computed within each customer. ascending=False makes the largest 1, and method='first' breaks ties by order of appearance (the default 'average' gives tied rows 1.5, and 'dense' gives them the same rank). Plain df['amount'].rank() ranks across all customers. SQL equivalent: ROW_NUMBER() OVER (PARTITION BY cust ORDER BY amount DESC).",
        code="import pandas as pd\ndf = pd.DataFrame({\"cust\": [\"a\", \"a\", \"b\", \"a\"], \"amount\": [5, 9, 1, 7]})",
        diagram="""cust  amount | rank
a       5    |  3
a       9    |  1
b       1    |  1   <- a new customer restarts at 1
a       7    |  2""",
        topic="groupby-advanced", level=3),
    mcq("`clicked` is a bool column. What does `df.groupby('ad')['clicked'].mean()` give you?",
        ["The share of rows with a click, per ad",
         "The number of rows with a click, per ad",
         "The share of all clicks that each ad received",
         "A TypeError, because booleans have no mean"], 0,
        "True counts as 1 and False as 0.",
        "The mean of a 0/1 column is the proportion of 1s, so this is the click-through rate (or conversion rate, churn rate...) per group in one line. sum() would give the click count. mean() divides by the ad's own number of rows, not by the total number of clicks. It's the pandas version of AVG(CASE WHEN clicked THEN 1 ELSE 0 END), and a common way to build rate features or check label balance per segment.",
        code="import pandas as pd\ndf = pd.DataFrame({\"ad\": [\"A\", \"A\", \"B\", \"B\", \"B\"], \"clicked\": [True, False, True, True, False]})\nprint(df.groupby(\"ad\")[\"clicked\"].mean().round(2).tolist())",
        topic="groupby-advanced", level=3),
    out("import pandas as pd\nimport numpy as np\ndf = pd.DataFrame({\"g\": [\"a\", \"a\"], \"v\": [np.nan, 2.0]})\nprint(df.groupby(\"g\")[\"v\"].first().tolist(), df.groupby(\"g\")[\"v\"].nth(0).tolist())",
        ["[2.0] [nan]", "[nan] [nan]", "[2.0] [2.0]", "[nan] [2.0]"], 0,
        "One of them skips missing values, the other is purely positional.",
        "groupby().first() returns the first NON-NULL value in each column of the group, so it skips the NaN and gives 2.0. nth(0) returns the literal first row, NaN included. "
        "With several columns, first() can stitch together values from different rows into a row that never existed. "
        "For 'the earliest record per user', sort and use nth(0), head(1) or drop_duplicates(keep='first'), not first().",
        topic="groupby-advanced", level=4),
    tf("`df.groupby('g').last()` returns, for each group, exactly the group's last row, the same values as `df.groupby('g').tail(1)`.", False,
        "Check how last() treats NaN.",
        "last() takes the last non-null value per column, so with v = [1.0, NaN] it returns 1.0, while tail(1) returns the real last row with NaN. With several columns, last() can mix values from different rows. "
        "In an event log that matters: 'the user's latest status' via last() can report a status from an older event because the newest row had a blank.",
        code="import pandas as pd\nimport numpy as np\ndf = pd.DataFrame({\"g\": [\"a\", \"a\"], \"v\": [1.0, np.nan]})\nprint(df.groupby(\"g\")[\"v\"].last().tolist(), df.groupby(\"g\").tail(1)[\"v\"].tolist())",
        topic="groupby-advanced", level=4),
    mcq("Which groupby method returns a result with exactly one row per ORIGINAL row (same index as df), and only allows a function that returns either a scalar per group or a same-length result?",
        ["transform",
         "aggregate",
         "apply",
         "filter"], 0,
        "Think about the output shape of each method.",
        "aggregate (agg) reduces each group to one row. filter returns a subset of the original rows. apply can return anything (scalar, Series, frame) and pandas guesses how to glue it together. transform is the only one that guarantees the original shape and index, so its output can be assigned straight back as a column. Picking the method by output shape is the quickest way to answer this in an interview.",
        topic="groupby-advanced", level=4,
        diagram="""df (6 rows, 2 groups)
agg        -> 2 rows    (one per group)
transform  -> 6 rows    (same index as df)
filter     -> <=6 rows  (whole groups kept/dropped)
apply      -> any shape (flexible, slow)"""),
    fill("To group by a categorical column and get only the categories that actually appear (no empty groups), pass `observed=____`.",
        "True",
        "It's a boolean, and pandas 3.0 makes it the default.",
        "observed=True limits the result to category values (or combinations) present in the data. In pandas 2.2 the default is still False for categoricals, which adds empty groups and warns. "
        "Being explicit keeps results identical across versions and avoids the cartesian-product blow-up with several categorical keys.",
        topic="groupby-advanced", level=3),
    # ------------------------------------------------------------------ merge / reshape (round 2)
    out("import pandas as pd\na = pd.DataFrame({\"k\": [1, 1, 1, 2]})\nb = pd.DataFrame({\"k\": [1, 1, 2, 2, 3]})\nprint(len(a.merge(b, on=\"k\")), len(a.merge(b, on=\"k\", how=\"left\")), len(a.merge(b, on=\"k\", how=\"outer\")))",
        ["8 8 9", "4 4 5", "6 6 7", "8 4 9"], 0,
        "For each key, rows = (left count) x (right count).",
        "Key 1: 3 x 2 = 6 rows. Key 2: 1 x 2 = 2. Inner = 8. Every left key has a match, so left is also 8, not 4: a left join keeps all left rows but still multiplies them. Outer adds the unmatched right key 3: 9. "
        "The tempting '4' assumes a left join can't grow the left table. It can whenever the right key is duplicated. "
        "Before any join, check value_counts() of the key on both sides. That's the cardinality check a DBA does before writing the JOIN.",
        topic="merge", level=3,
        diagram="""key   left  right   rows
 1      3  x  2   =  6
 2      1  x  2   =  2
 3      0     1   (outer only) 1
inner/left = 8, outer = 9"""),
    tf("`a.merge(b, on='k')` keeps the row index of `a`, so you can still look up merged rows by their old labels.", False,
        "Check m.index after a merge on columns.",
        "A merge on columns builds a brand-new frame with a fresh RangeIndex 0..n-1. a's labels (say 'r1', 'r2') are gone. Rows can be duplicated or dropped, so there's no single 'old label' to keep. "
        "If you need the original id, keep it as a column (a.reset_index()) before merging, or join on the index explicitly with left_index=True / DataFrame.join.",
        code="import pandas as pd\na = pd.DataFrame({\"k\": [1, 2], \"x\": [5, 6]}, index=[\"r1\", \"r2\"])\nb = pd.DataFrame({\"k\": [2, 1], \"y\": [7, 8]})\nm = a.merge(b, on=\"k\", how=\"left\")\nprint(m.index.tolist(), m[\"y\"].tolist())",
        topic="merge", level=3),
    out("import pandas as pd\na = pd.DataFrame({\"k\": [1, 2]})\nb = pd.DataFrame({\"k\": [2]})\nm = a.merge(b, on=\"k\", how=\"left\", indicator=True)\nprint(m[\"_merge\"].value_counts().to_dict())",
        ["{'left_only': 1, 'both': 1, 'right_only': 0}", "{'left_only': 1, 'both': 1}", "{'both': 1, 'left_only': 1}", "{1: 1, 2: 1}"], 0,
        "What dtype is the _merge column?",
        "_merge is a categorical with three fixed categories: left_only, right_only and both. value_counts on a categorical reports every category, including ones with zero rows, so right_only: 0 shows up even though a left join can't produce it. "
        "It's harmless here, but the same behaviour gives zero-count rows in groupby and value_counts reports on any category column. Filter with m['_merge'] == 'left_only' to find unmatched rows.",
        topic="merge", level=4),
    mcq("Which pandas expression is the equivalent of the SQL anti-join `SELECT * FROM a WHERE NOT EXISTS (SELECT 1 FROM b WHERE b.k = a.k)`?",
        ["a[~a['k'].isin(b['k'])]",
         "a[a['k'].isin(b['k'])]",
         "b[~b['k'].isin(a['k'])]",
         "a.merge(b, on='k', how='left')"], 0,
        "Which table's rows do you want back, and should the key be present or absent in the other one?",
        "isin builds a membership mask and ~ negates it, so you keep a's rows with no partner in b, without duplicating anything. Without ~ you get the opposite (a semi-join), and swapping a and b answers the question for the other table. A plain left join keeps every row of a (and can multiply them). For multi-column keys, use merge(how='left', indicator=True) and keep _merge == 'left_only'. Use it to find orders with no customer record before training.",
        code="import pandas as pd\na = pd.DataFrame({\"k\": [1, 2, 3]})\nb = pd.DataFrame({\"k\": [2]})",
        diagram="""a.k | isin(b.k) | ~isin
 1  |   False   | True   <- kept
 2  |   True    | False
 3  |   False   | True   <- kept""",
        topic="merge", level=3),
    mcq("You enrich 1M click events with a `user_daily_stats` table (one row per user PER DAY) using `events.merge(stats, on='user_id', how='left')`. Training data grows to 30M rows. What's wrong, and what's the right join?",
        ["Each event matches all of the user's days; join on user and date",
         "Each event keeps unmatched users; use how='inner' instead",
         "Each event is repeated by the left join; use how='right' instead",
         "Each event is stored once per column; use pd.concat instead"], 0,
        "What is the grain of each table?",
        "The stats table's grain is (user, day), but you joined on user only, so each event matches about 30 rows. Each event now also carries stats from days AFTER it happened, so this is leakage as well as duplication. Join on the full grain (user_id, date) with validate='many_to_one', or use merge_asof(by='user_id', direction='backward') so each event only sees stats computed before its timestamp. An inner or right join on user_id alone multiplies rows in the same way. This is the most expensive kind of join bug: the job runs fine and the offline metrics look great.",
        topic="merge", level=4,
        analogy="Joining an orders table to a price-history table on product_id alone: every order picks up every price the product ever had."),
    mcq("What are the columns of `df.pivot_table(index='d', values='v', aggfunc=['sum', 'count'])`?",
        ["Two pairs: ('sum', 'v') and ('count', 'v')",
         "Two pairs: ('v', 'sum') and ('v', 'count')",
         "Two plain names: 'sum' and 'count'",
         "Two plain names: 'v_sum' and 'v_count'"], 0,
        "p['sum'] works on the result, and it returns a DataFrame.",
        "With a list of functions, pandas puts the function name on the outer column level and the value column underneath, giving MultiIndex columns. Most downstream tools (CSV, scikit-learn, parquet with some engines) want flat names. "
        "Flatten with p.columns = ['_'.join(c) for c in p.columns] to get 'sum_v', 'count_v'. Or use groupby().agg(v_sum=('v', 'sum'), ...) named aggregation, which gives flat names directly.",
        code="import pandas as pd\ndf = pd.DataFrame({\"d\": [\"x\", \"x\", \"y\"], \"v\": [1, 2, 3]})\np = df.pivot_table(index=\"d\", values=\"v\", aggfunc=[\"sum\", \"count\"])\nprint(p.columns.tolist())",
        topic="reshape", level=3),
    out("import pandas as pd\na = pd.Series([\"M\", \"M\", \"F\", \"F\", \"F\"], name=\"sex\")\nb = pd.Series([\"y\", \"n\", \"y\", \"y\", \"n\"], name=\"smoker\")\nprint(pd.crosstab(a, b, normalize=\"index\").round(2).values.tolist())",
        ["[[0.33, 0.67], [0.5, 0.5]]", "[[0.5, 0.5], [0.33, 0.67]]", "[[0.2, 0.4], [0.2, 0.2]]", "[[0.5, 0.67], [0.5, 0.33]]"], 0,
        "Rows and columns are sorted (F before M, n before y); normalize='index' makes each row sum to 1.",
        "Row F has n=1 and y=2 out of 3, so [0.33, 0.67]. Row M has n=1 and y=1, so [0.5, 0.5]. normalize='index' gives conditional rates P(smoker | sex). The third option is normalize='all' (share of the grand total), a different question. "
        "Rates per segment are what you compare when checking whether a feature separates the target. Raw counts mislead when groups have different sizes.",
        topic="reshape", level=3),
    tf("`pivot_table` (like `groupby`) silently drops rows whose index key is NaN.", True,
        "pivot_table is built on groupby.",
        "pivot_table groups by its index/columns keys and inherits groupby's default of dropping NaN keys, so the NaN row's values vanish from every cell and from the totals (margins=True). "
        "Totals that don't match df['v'].sum() are the symptom. Fill the key first (df['d'].fillna('unknown')) if missing categories should be reported.",
        code="import pandas as pd\nimport numpy as np\ndf = pd.DataFrame({\"d\": [\"x\", np.nan, \"y\"], \"c\": [\"m\", \"m\", \"m\"], \"v\": [1, 2, 3]})\nprint(df.pivot_table(index=\"d\", columns=\"c\", values=\"v\", aggfunc=\"sum\")[\"m\"].tolist())",
        topic="reshape", level=4),
    out("import pandas as pd\nimport numpy as np\nw = pd.DataFrame({\"m\": [1.0, np.nan], \"n\": [3.0, 4.0]}, index=[\"x\", \"y\"])\nprint(len(w.stack()), len(w.stack(future_stack=True)))",
        ["3 4", "4 4", "3 3", "4 3"], 0,
        "The legacy stack has a dropna default; the new implementation doesn't.",
        "In pandas 2.2 the legacy stack() drops cells that are NaN (here ('y', 'm')), giving 3 values. future_stack=True opts into the pandas 3.0 behaviour, which keeps every cell, NaN included: 4. "
        "If you reshape wide to long and then count observations per id, the legacy version quietly loses rows, and the count changes when you upgrade. Pass future_stack=True and drop NaN explicitly when you mean it.",
        topic="reshape", level=4),
    fill("To add a `_merge` column that says whether each row came from the left table, the right table or both, call `a.merge(b, on='k', how='outer', ____=True)`.",
        "indicator",
        "It indicates where each row came from.",
        "indicator=True adds a categorical _merge column with values left_only, right_only and both. value_counts() on it is a one-line join audit, and filtering on 'left_only' gives an anti-join. "
        "Run it after every important merge in a data pipeline, the way you'd check row counts after a SQL JOIN.",
        topic="merge", level=3),
    # ------------------------------------------------------------------ windows
    out("import pandas as pd\ns = pd.Series([2, 4, 6, 8])\nprint(s.rolling(3, min_periods=1).mean().tolist())",
        ["[2.0, 3.0, 4.0, 6.0]", "[nan, nan, 4.0, 6.0]", "[2.0, 3.0, 4.0, 5.0]", "[4.0, 6.0]"], 0,
        "min_periods=1 lets the window produce a value as soon as it has one observation.",
        "rolling(3) normally needs 3 values, so the first two outputs are NaN. With min_periods=1 the early windows use what they have: [2] gives 2, [2, 4] gives 3, then [2, 4, 6] gives 4 and [4, 6, 8] gives 6. "
        "[2.0, 3.0, 4.0, 5.0] is the expanding mean, which never forgets old values. "
        "Be aware that the first rows' features are computed from fewer points and are noisier. Some teams add a 'window_count' feature so the model knows.",
        topic="windows", level=3),
    fill("To compute a running mean over ALL rows so far (a window that only grows), call `s.____().mean()`.",
        "expanding",
        "It is a sibling of rolling(), but it takes no window size.",
        "expanding() includes every row from the start up to the current one, so s.expanding().mean() is the cumulative average: [2, 4, 6, 8] gives [2.0, 3.0, 4.0, 5.0]. cumsum/cummax are special cases. "
        "In SQL that's AVG(x) OVER (ORDER BY t ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW).",
        code="import pandas as pd\ns = pd.Series([2, 4, 6, 8])\n# wanted: [2.0, 3.0, 4.0, 5.0]",
        topic="windows", level=3),
    out("import pandas as pd\nidx = pd.to_datetime([\"2024-01-01\", \"2024-01-02\", \"2024-01-05\", \"2024-01-06\"])\ns = pd.Series([1, 2, 3, 4], index=idx)\nprint(s.rolling(\"2D\").sum().tolist(), s.rolling(2).sum().tolist())",
        ["[1.0, 3.0, 3.0, 7.0] [nan, 3.0, 5.0, 7.0]", "[nan, 3.0, 5.0, 7.0] [nan, 3.0, 5.0, 7.0]", "[1.0, 3.0, 5.0, 7.0] [nan, 3.0, 5.0, 7.0]", "[1.0, 3.0, 3.0, 7.0] [1.0, 3.0, 3.0, 7.0]"], 0,
        "'2D' means 'the last 2 days of time', not 'the last 2 rows'.",
        "A time-based window looks back over (t - 2 days, t]. On 5 Jan the previous row is 3 days old, so only 3 itself is in the window. The row-count window rolling(2) blindly pairs 5 Jan with 2 Jan and gives 5. Time windows also default to min_periods=1, so the first value is 1.0, not NaN. "
        "For irregular event data (sessions, transactions), time windows are what you mean by 'spend in the last 7 days'. Row windows quietly reach back months for inactive users.",
        topic="windows", level=4,
        diagram="""date : 01   02   .    .   05   06
value: 1    2              3    4
'2D' : 1   1+2            3   3+4   <- by time
 2   : nan 1+2           2+3  3+4   <- by rows"""),
    out("import pandas as pd\ns = pd.Series([0.0, 10.0, 10.0])\nprint(s.ewm(alpha=0.5, adjust=False).mean().tolist())",
        ["[0.0, 5.0, 7.5]", "[0.0, 6.667, 8.571]", "[0.0, 10.0, 10.0]", "[nan, 5.0, 7.5]"], 0,
        "With adjust=False: y_t = alpha * x_t + (1 - alpha) * y_(t-1).",
        "The recursive form starts at y0 = 0. Then y1 = 0.5*10 + 0.5*0 = 5, and y2 = 0.5*10 + 0.5*5 = 7.5. Recent values weigh more, and old ones fade geometrically without ever fully dropping out. "
        "[0.0, 6.667, 8.571] is the default adjust=True result, which normalises the weights over the finite history. "
        "EWMs are popular trend features because they react faster than a long rolling mean and need no window length.",
        topic="windows", level=3),
    mcq("`s = [0, 10, 10]`. Why does `s.ewm(alpha=0.5).mean()` (default `adjust=True`) give [0.0, 6.667, 8.571] instead of the recursive [0.0, 5.0, 7.5]?",
        ["It divides by the sum of the weights used so far",
         "It leaves the first value out of the average",
         "It swaps alpha for 2 / (span + 1) in the weights",
         "It multiplies each result by 1 / (1 - alpha)"], 0,
        "Write y_1 as a weighted average of x_1 and x_0 with weights 1 and 0.5.",
        "With adjust=True, y_t = sum(w_i * x_(t-i)) / sum(w_i) with w_i = (1 - alpha)^i, i.e. weights 1, 0.5, 0.25, ... y1 = (1*10 + 0.5*0) / 1.5 = 6.667, and y2 = (10 + 5 + 0) / 1.75 = 8.571. The recursive form instead treats y0 = x0 as if it summarised an infinite past, which drags early values towards x0. The two converge as the history grows. Make sure training and serving use the SAME setting, or the features will drift for new users with short histories.",
        code="import pandas as pd\ns = pd.Series([0.0, 10.0, 10.0])\nprint(s.ewm(alpha=0.5).mean().round(3).tolist())",
        topic="windows", level=4),
    mcq("A teammate builds a feature with `df['smooth'] = df['sales'].rolling(7, center=True).mean()` for a model that forecasts tomorrow's sales. What's the problem?",
        ["Each window also covers the 3 days after its row",
         "Each window also covers 7 days before its row",
         "Each window needs an even number of days to be centred",
         "Each window gives its middle day the largest weight"], 0,
        "Where does a centred window reach?",
        "A centred 7-row window spans t-3..t+3. It's fine for plotting a smoothed history, but as a feature each row sees its own future, which won't exist at prediction time, so offline accuracy looks great and production accuracy collapses. For features, use trailing windows that end before the prediction point: df['sales'].shift(1).rolling(7).mean().",
        code="import pandas as pd\ns = pd.Series([1, 2, 3, 4, 5])\nprint(s.rolling(3, center=True).mean().tolist())",
        topic="windows", level=3),
    tf("A time-based window like `s.rolling('3D')` raises ValueError if the DatetimeIndex is not sorted.", True,
        "A time window needs to know which rows are 'the last 3 days'.",
        "Time windows walk forward through the index and need it to be monotonic, so pandas raises ValueError: index values must be monotonic. Row-count windows don't check, and on unsorted data they silently compute nonsense. "
        "Always sort_index() (or sort_values('ts')) before any window or shift feature. Data from parallel jobs or UNION queries is rarely in time order.",
        code="import pandas as pd\nidx = pd.to_datetime([\"2024-01-02\", \"2024-01-01\", \"2024-01-03\"])\ns = pd.Series([1, 2, 3], index=idx)\nprint(s.sort_index().rolling(\"3D\").sum().tolist())",
        topic="windows", level=3),
    out("import pandas as pd\nimport numpy as np\ns = pd.Series([1, np.nan, 3, 4])\nprint(s.rolling(2).sum().tolist(), s.rolling(2, min_periods=1).sum().tolist())",
        ["[nan, nan, nan, 7.0] [1.0, 1.0, 3.0, 7.0]", "[nan, 1.0, 3.0, 7.0] [1.0, 1.0, 3.0, 7.0]", "[nan, nan, nan, 7.0] [nan, nan, nan, 7.0]", "[1.0, 1.0, 3.0, 7.0] [1.0, 1.0, 3.0, 7.0]"], 0,
        "min_periods counts non-NaN observations, not rows.",
        "With the default min_periods equal to the window (2), a window holding a NaN has only 1 valid value and returns NaN. A single NaN therefore wipes out two outputs (positions 1 and 2). With min_periods=1 the NaN is skipped: [1], [1, NaN] gives 1, [NaN, 3] gives 3, [3, 4] gives 7. "
        "Sensor gaps can spread NaN through a rolling feature this way, so decide on min_periods deliberately and log the share of NaN features.",
        topic="windows", level=4),
    mcq("A daily sales Series has missing days (no rows when the store was closed). What is the difference between `rolling(7)` and `rolling('7D')`?",
        ["rolling(7) covers 7 rows; rolling('7D') covers 7 calendar days",
         "rolling(7) covers 7 calendar days; rolling('7D') covers 7 rows",
         "rolling(7) skips the closed days; rolling('7D') fills them with 0",
         "rolling(7) gives one row per day; rolling('7D') gives one per week"], 0,
        "The store closes for a week. How far back does each window reach on the day it reopens?",
        "Integer windows count observations and know nothing about time. If the store was closed for a week, rolling(7) averages over two weeks of real time. Offset strings like '7D' define the window by timestamp, so the window size varies with the data density. "
        "Pick the one that matches the business definition ('last 7 trading days' vs 'last 7 days'), and remember that '7D' windows need a sorted DatetimeIndex (or on='ts').",
        topic="windows", level=3,
        analogy="ROWS BETWEEN 6 PRECEDING AND CURRENT ROW vs RANGE BETWEEN INTERVAL '6 days' PRECEDING AND CURRENT ROW in SQL."),
    # ------------------------------------------------------------------ ml-features
    out("import pandas as pd\ndf = pd.DataFrame({\"user\": [\"A\", \"A\", \"B\", \"B\"], \"amt\": [10, 20, 30, 40]})\nprint(df[\"amt\"].shift(1).tolist(), df.groupby(\"user\")[\"amt\"].shift(1).tolist())",
        ["[nan, 10.0, 20.0, 30.0] [nan, 10.0, nan, 30.0]", "[nan, 10.0, 20.0, 30.0] [nan, 10.0, 20.0, 30.0]", "[nan, 10.0, nan, 30.0] [nan, 10.0, nan, 30.0]", "[10.0, 20.0, 30.0, nan] [10.0, nan, 30.0, nan]"], 0,
        "Where does user B's first 'previous amount' come from in each version?",
        "A plain shift(1) on a stacked table lets user B's first row inherit user A's last amount (20), which mixes one customer's history into another's features. groupby('user').shift(1) restarts at each user, so B's first lag is NaN. "
        "This is the classic lag-feature bug. It doesn't crash, it just makes the model a little worse in a way that's hard to find.",
        topic="ml-features", level=3,
        analogy="LAG(amt) OVER (ORDER BY ...) vs LAG(amt) OVER (PARTITION BY user ORDER BY ...) in SQL.",
        diagram="""user amt  shift(1)  groupby.shift(1)
A    10    nan        nan
A    20    10         10
B    30    20 <- A!   nan
B    40    30         30"""),
    out("import pandas as pd\ndf = pd.DataFrame({\"u\": [\"A\", \"A\", \"A\", \"B\", \"B\"], \"y\": [1, 3, 5, 10, 20]})\nf = df.groupby(\"u\")[\"y\"].transform(lambda s: s.shift(1).rolling(2, min_periods=1).mean())\nprint(f.tolist())",
        ["[nan, 1.0, 2.0, nan, 10.0]", "[1.0, 2.0, 4.0, 10.0, 15.0]", "[nan, 2.0, 4.0, nan, 15.0]", "[nan, 1.0, 2.0, 5.0, 10.0]"], 0,
        "Shift first (exclude today), then roll, and do both inside each user.",
        "For A: the shifted values are [nan, 1, 3], and a 2-window mean with min_periods=1 gives [nan, 1, 2]. For B: [nan, 10] gives [nan, 10]. Each row only sees that user's strictly earlier targets. "
        "[1.0, 2.0, 4.0, ...] is the leaky version without shift: every row's feature includes its own label. [.., 5.0, ..] lets A's history bleed into B. "
        "This 'groupby, shift, then roll' recipe is the standard leak-free 'average of last k outcomes' feature.",
        topic="ml-features", level=4),
    out("import pandas as pd\ndf = pd.DataFrame({\"u\": [\"A\", \"A\", \"A\"], \"day\": [3, 1, 2], \"y\": [30, 10, 20]})\nprint(df.groupby(\"u\")[\"y\"].shift(1).tolist(), df.sort_values(\"day\").groupby(\"u\")[\"y\"].shift(1).tolist())",
        ["[nan, 30.0, 10.0] [nan, 10.0, 20.0]", "[nan, 10.0, 20.0] [nan, 10.0, 20.0]", "[20.0, nan, 10.0] [nan, 10.0, 20.0]", "[nan, 30.0, 10.0] [nan, 30.0, 10.0]"], 0,
        "shift works on row order, not on the day column.",
        "groupby().shift(1) takes 'the previous row in the group', whatever order the rows are in. Unsorted, day 1 gets day 3's value (30) as its 'previous' value, so the past is filled from the future. After sort_values('day') the lags are correct: [nan, 10, 20] in day order. "
        "Sort by (entity, time) before every lag, diff, cumsum or rolling feature, and assert df['day'].is_monotonic_increasing inside each group if you can.",
        topic="ml-features", level=4),
    mcq("For target-encoding `city`, you replace each row's value with the mean target of the OTHER rows in its city (leave-one-out). For city P with targets [1, 0, 1], what are the encodings?",
        ["[0.5, 1.0, 0.5]",
         "[0.67, 0.67, 0.67]",
         "[1.0, 0.0, 1.0]",
         "[0.5, 0.0, 0.5]"], 0,
        "For each row, cross out its own target and average what is left.",
        "Leave-one-out = (group sum - own y) / (group count - 1). Rows with y=1 get (2 - 1)/2 = 0.5, and the row with y=0 gets (2 - 0)/2 = 1.0. The plain mean 0.67 includes each row's own label, which is direct target leakage, and it's strongest for small categories. "
        "LOO itself can still leak, because the encoding is anti-correlated with the row's own label (y=1 rows get lower values), and flexible models exploit that. K-fold (out-of-fold) encoding plus smoothing towards the global mean is the safer default.",
        code="import pandas as pd\ndf = pd.DataFrame({\"city\": [\"P\", \"P\", \"P\", \"G\", \"G\"], \"y\": [1, 0, 1, 1, 1]})\ng = df.groupby(\"city\")[\"y\"]\nloo = (g.transform(\"sum\") - df[\"y\"]) / (g.transform(\"count\") - 1)\nprint(loo.round(2).tolist())",
        topic="ml-features", level=4),
    mcq("Your features use 30-day trailing windows and the label is 'did the user churn in the NEXT 30 days'. You split by time at 1 June. Why do careful teams leave a 30-day gap between the last training row and the first test row?",
        ["The labels of late-May rows are built from days in June",
         "The windows of late-May rows need 30 NaN rows to warm up",
         "The features of late-May rows are built from days in June",
         "The labels of early-June rows are built from days in May"], 0,
        "Over which dates is the label of a 31-May row computed?",
        "A 31-May row's label is built from 1-30 June, the same days the test rows are evaluated on. A time split alone still leaks the near future through the labels. Leaving a gap the size of the label horizon ('purging' or 'embargo') removes that overlap. June features that look back into May are fine: that history is known at prediction time. In scikit-learn, TimeSeriesSplit(gap=...) leaves such a gap. Without it, offline metrics can look better than what you'll see in production.",
        topic="ml-features", level=4,
        diagram="""train rows ....... May31 | gap 30d | test rows June...
May31 label window: [Jun1 ---- Jun30]
                     ^ overlaps test without the gap"""),
    mcq("At serving time a request has city 'z', which training never saw. You encode with `pd.get_dummies(pd.Categorical(req['city'], categories=train_cats))`. What does the encoded row look like?",
        ["All the training columns, each set to 0",
         "All the training columns, plus a new one for z",
         "All the training columns, each set to NaN",
         "No row at all, because z raises a KeyError"], 0,
        "The categories list is fixed. What does pd.Categorical store for a value outside it?",
        "pd.Categorical with explicit categories turns unknown values into NaN (code -1). get_dummies then emits exactly one column per training category, and the unseen row is all zeros. The schema stays identical to training, which is what the model needs. "
        "That's the pandas equivalent of OneHotEncoder(handle_unknown='ignore'). Save train_cats with the model and use them at both training and serving time.",
        code="import pandas as pd\ncats = [\"a\", \"b\", \"c\"]\nreq = pd.Series(pd.Categorical([\"b\", \"z\"], categories=cats))\nd = pd.get_dummies(req)\nprint(d.columns.tolist(), d.sum(axis=1).tolist())",
        topic="ml-features", level=3),
    mcq("What's wrong with `df['avg3'] = df.groupby('store')['sales'].transform(lambda s: s.rolling(3).mean())` as a feature for predicting `sales`?",
        ["Each window includes the row's own sales, which is the label",
         "Each window mixes the sales of several stores into one mean",
         "Each window covers the next 2 rows as well as the current one",
         "Each window is one row per store, so it can't be a column"], 0,
        "Which three rows does rolling(3) use for today's row?",
        "Trailing windows include the current row by default, so 'average of the last 3 days' contains today's sales, the very value you're predicting. The model learns to read the answer off the feature. The fix is s.shift(1).rolling(3).mean() inside the group. Mixing stores isn't the problem here, since groupby already separates them. A feature that correlates suspiciously well with the label is the usual sign of this bug.",
        topic="ml-features", level=3),
    tf("Out-of-fold target encoding (each fold's rows are encoded with category means computed on the OTHER folds) stops a row's own label from leaking into its feature.", True,
        "Is the row's own target ever part of the statistic it receives?",
        "With K-fold encoding, the statistic for a row comes only from rows in other folds, so its own label never enters its feature. That's what makes it safe to train on. At test time you encode with means from the full training set. "
        "Adding smoothing (blending with the global mean, weighted by category size) protects rare categories, whose means are mostly noise.",
        topic="ml-features", level=4,
        analogy="Like grading each student's essay with a rubric calibrated on the other classes' essays, never on their own."),
    fill("To make a rolling feature use only PAST rows (excluding the current one), write `s.____(1).rolling(3).mean()`.",
        "shift",
        "Move the data down one row first.",
        "shift(1) moves every value down a row, so the window ending at row t only contains t-1, t-2 and t-3. Without it, the current row (often the label) is inside its own feature. "
        "In SQL it's ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING instead of ... AND CURRENT ROW.",
        topic="ml-features", level=3),
    # ------------------------------------------------------------------ datetime / missing / duplicates (round 2)
    out("import pandas as pd\nidx = pd.date_range(\"2024-03-30\", periods=3, freq=\"D\", tz=\"Europe/Berlin\")\nprint(idx[2] - idx[0], (idx[2] - idx[0]) / pd.Timedelta(hours=1))",
        ["1 days 23:00:00 47.0", "2 days 00:00:00 48.0", "2 days 01:00:00 49.0", "TypeError"], 0,
        "Europe switches to summer time on the last Sunday of March.",
        "freq='D' on a tz-aware range means 'same wall-clock time each calendar day'. On 31 March 2024 Berlin clocks jumped from 02:00 to 03:00, so that day has only 23 hours, and the elapsed time from 30 March to 1 April midnight is 47 hours. "
        "A feature like 'hours since signup' or a model of hourly load is off by one around every DST change if you mix calendar and absolute time. Store timestamps in UTC, and convert to local time only for calendar features (hour of day, weekday).",
        topic="datetime", level=4,
        analogy="The same rule backend teams use: store UTC in the database and localise only in the UI."),
    mcq("You parse `['2024-01-01 10:00+05:30', '2024-01-01 10:00+00:00']` with `pd.to_datetime(...)` in pandas 2.2 and get an object Index, not a DatetimeIndex. Why, and what's the fix?",
        ["One datetime64 column holds one timezone; pass utc=True",
         "One datetime64 column holds no timezone; strip the offsets",
         "These strings are not valid dates; pass errors='coerce'",
         "These strings have no seconds; pass format='ISO8601'"], 0,
        "What dtype would hold +05:30 and +00:00 at the same time?",
        "datetime64[ns, tz] has one timezone per column. With two different fixed offsets pandas 2.2 can't pick one, so it returns plain Python datetime objects in an object Index and gives a FutureWarning. pandas 3 raises instead. utc=True converts each value to the same instant in UTC (04:30 and 10:00 here), giving a proper DatetimeIndex you can sort, resample and subtract. Stripping the offsets would make two different instants look equal. Logs collected from servers in different regions hit this constantly.",
        code="import pandas as pd\nt = pd.to_datetime([\"2024-01-01 10:00+05:30\", \"2024-01-01 10:00+00:00\"])\nprint(type(t).__name__, t.dtype)",
        topic="datetime", level=4),
    out("import pandas as pd\ns = pd.Series(range(10), index=pd.date_range(\"2024-01-01\", periods=10, freq=\"D\"))\nr = s.resample(\"W\").sum()\nprint(str(r.index[0].date()), r.tolist())",
        ["2024-01-07 [21, 24]", "2024-01-01 [21, 24]", "2024-01-07 [28, 17]", "2024-01-01 [0, 45]"], 0,
        "'W' is an alias for 'W-SUN'. Which edge labels a weekly bin?",
        "Weekly bins end on Sunday and are labelled by that end date. 1 Jan 2024 was a Monday, so the first bin covers 1-7 Jan (0+...+6 = 21) and is labelled 2024-01-07. 8-10 Jan sum to 24. "
        "If you join these weekly aggregates back to daily rows by the label date, every day lines up with the FOLLOWING Sunday's total, which includes days after it. Use 'W-MON' with label='left', or be explicit about the edge.",
        topic="datetime", level=3),
    out("import pandas as pd\ns = pd.Series([1, 2, 3, 4], index=pd.date_range(\"2024-01-01 00:00\", periods=4, freq=\"30min\"))\nprint(s.resample(\"h\").mean().tolist(), s.resample(\"h\", closed=\"right\", label=\"right\").mean().tolist())",
        ["[1.5, 3.5] [1.0, 2.5, 4.0]", "[1.5, 3.5] [1.5, 3.5]", "[1.0, 2.5, 4.0] [1.5, 3.5]", "[1.5, 3.5] [2.5, 4.0]"], 0,
        "Default hourly bins are [00:00, 01:00): left-closed, left-labelled.",
        "Default: [00:00, 01:00) holds 1 and 2 (mean 1.5), and [01:00, 02:00) holds 3 and 4 (mean 3.5). With closed='right' the bins become (23:00, 00:00], (00:00, 01:00] and (01:00, 02:00], holding [1], [2, 3] and [4]: three bins with means 1.0, 2.5 and 4.0. "
        "Data vendors disagree on this (a bar labelled 10:00 can mean 09:00-10:00 or 10:00-11:00). Getting it wrong shifts every feature by one bucket, which is a subtle leak.",
        topic="datetime", level=4),
    out("import pandas as pd\ns = pd.Series([1, 2, 3, 4, 5, 6, 7, 8, 9, 100])\nlo, hi = s.quantile(0.1), s.quantile(0.9)\nprint(round(lo, 2), round(hi, 2), round(s.clip(lo, hi).max(), 2))",
        ["1.9 18.1 18.1", "1 9 9", "1.0 100.0 100.0", "2 9 9"], 0,
        "quantile interpolates linearly between sorted values by default.",
        "With 10 values, the 0.1 quantile sits at position 0.9 between 1 and 2, giving 1.9. The 0.9 quantile sits at position 8.1 between 9 and 100, giving 9 + 0.1*91 = 18.1. clip caps the 100 at 18.1. "
        "Note how far one outlier pulls the upper cap. Winsorising by quantiles is common, but on small groups the cap can be far from 'typical' data. Compute the caps on the training split and reuse them on test.",
        topic="missing", level=3),
    mcq("You cap outliers with `s.clip(s.quantile(0.01), s.quantile(0.99))` on the whole dataset, then split into train and test. What's the issue?",
        ["The caps were computed with test rows included",
         "The caps should be computed on each set separately",
         "The caps drop 2% of the rows, so the sets shrink",
         "The caps turn the outliers into missing values"], 0,
        "Is a quantile something learned from data?",
        "Any number computed from data (mean, std, quantile caps, bin edges) is a fitted parameter. Computing it on all rows lets the test distribution shape the training features. The leak is small on big i.i.d. data, but it's still wrong and can be large for time series, where the future's extremes set today's caps. Treat caps like a scaler: fit on train, save lo/hi, and apply the same numbers to test and serving. clip changes extreme values to the cap; it doesn't drop rows or create NaN.",
        topic="ml-prep", level=4,
        analogy="Like setting an API's rate-limit thresholds from last month's traffic, not from the traffic you're about to test against."),
    tf("`s.value_counts(normalize=True)` divides by the number of non-missing values, so with `dropna=False` the same categories get smaller shares.", True,
        "What's the denominator when NaN is excluded?",
        "On ['a', 'a', None, 'b'] the default excludes the None: a = 2/3 and b = 1/3. With dropna=False, NaN becomes its own row and the denominator becomes 4: a = 0.5, NaN = 0.25, b = 0.25. "
        "Class-balance or 'percentage of users per plan' reports can differ just because of this flag. State which denominator you used.",
        code="import pandas as pd\ns = pd.Series([\"a\", \"a\", None, \"b\"])\nprint(s.value_counts(normalize=True).round(2).tolist(), s.value_counts(normalize=True, dropna=False).round(2).tolist())",
        topic="duplicates", level=3),
    mcq("A sensor table stacks several devices. Missing readings are filled with `df['v'].ffill()`. Why is `df.groupby('device')['v'].ffill()` usually what you want?",
        ["A plain ffill carries device A's last reading into device B",
         "A plain ffill fills backwards when the first reading is missing",
         "A plain ffill uses the mean of all devices for each gap",
         "A plain ffill stops at the first gap and leaves the others"], 0,
        "Does a plain ffill ever look at the device column?",
        "ffill copies the previous ROW's value, whatever entity it belongs to. On a stacked table that leaks one device's (or user's, or patient's) data into another's. groupby('device').ffill() keeps fills within each device, and a device whose first reading is missing stays NaN, which is honest. "
        "Sort by (device, time) first, and consider limit= so a device that went offline for a week isn't 'filled' with stale values.",
        code="import pandas as pd\nimport numpy as np\ndf = pd.DataFrame({\"device\": [\"A\", \"A\", \"B\", \"B\"], \"v\": [1.0, np.nan, np.nan, 4.0]})\nprint(df[\"v\"].ffill().tolist(), df.groupby(\"device\")[\"v\"].ffill().tolist())",
        topic="missing", level=3),
    # ------------------------------------------------------- round 3: conceptual
    tf("`s.str.upper()` changes the Series `s` in place, so you don't need to assign the result.", False,
        "Do pandas methods usually modify the original or return a new object?",
        "Like almost every pandas method, .str.upper() returns a NEW Series and leaves s untouched. Write s = s.str.upper() or df['name'] = df['name'].str.upper(). "
        "A classic beginner bug is calling the method on its own line and wondering why the data never changed, the same as calling .trim() on a JavaScript string and ignoring the return value.",
        topic="strings", level=1),
    tf("When you load a CSV with `pd.read_csv`, an empty cell becomes NaN.", True,
        "What would pandas put in a numeric column where nothing was written?",
        "read_csv treats empty fields as missing and stores NaN (a numeric column with a gap becomes float64). So df.isna().sum() right after loading shows you where the gaps are. "
        "This is the first check in any ETL job: count the missing cells per column before you trust the data.",
        topic="missing", level=1),
    tf("`s.value_counts()` lists the most frequent value first.", True,
        "Think 'top N' report.",
        "value_counts sorts by count, descending, so .head(5) gives the five most common values, like SELECT city, COUNT(*) ... GROUP BY city ORDER BY 2 DESC. Pass sort=False to keep first-seen order. "
        "It's the quickest way to spot a dominant class, a typo variant or a placeholder value like 'unknown'.",
        topic="duplicates", level=1),
    fill("The SQL query `SELECT city, SUM(sales) FROM df GROUP BY city` becomes `df.____('city')['sales'].sum()` in pandas.",
        "groupby",
        "The pandas method is named after the SQL clause.",
        "groupby splits the rows by key, sum() reduces each group, and the results are combined into one Series indexed by city: split-apply-combine. "
        "If you know GROUP BY, you already know the mental model; the pandas extras are transform (a window function) and filter (HAVING).",
        analogy="GROUP BY city in SQL: one bucket of rows per city, one total per bucket.",
        topic="groupby", level=1),
    mcq("You have `jan` and `feb` DataFrames with the same columns (one row per order). Which line stacks them into one table of all orders?",
        ["pd.concat([jan, feb], ignore_index=True)",
         "pd.concat([jan, feb], axis=1)",
         "jan.append(feb, ignore_index=True)",
         "pd.merge(jan, feb, on='order_id')"], 0,
        "Stacking rows is a UNION, not a JOIN.",
        "pd.concat puts feb's rows under jan's; ignore_index=True renumbers them 0..n-1. axis=1 would glue the tables side by side, and merge matches rows by key (a JOIN), which is the wrong operation here. DataFrame.append was removed in pandas 2.0, so old tutorials that use it raise AttributeError.",
        topic="concat", level=1),
    mcq("Your `order_date` column holds strings like '2024-03-15' (dtype object). What must you do before `df['order_date'].dt.month` works?",
        ["df['order_date'] = pd.to_datetime(df['order_date'])",
         "df['order_date'] = df['order_date'].astype(str)",
         "df['order_date'] = df['order_date'].str.strip()",
         "df['order_date'] = df['order_date'].astype('category')"], 0,
        ".dt is only available on one kind of dtype.",
        "The .dt accessor exists only on datetime64 (and timedelta) columns; on strings it raises AttributeError. pd.to_datetime parses the text into real timestamps, and then .dt.month, .dt.day_name() and date arithmetic all work. "
        "Pass format='%Y-%m-%d' when you know it: it's faster and fails loudly on rows that don't fit.",
        topic="datetime", level=1),
    mcq("Which expression gives the FRACTION of missing values in each column (0.25 means a quarter missing)?",
        ["df.isna().mean()",
         "df.isna().sum()",
         "df.count() / df.shape[1]",
         "df.notna().sum() / len(df)"], 0,
        "You want a share, not a count. What is True worth as a number?",
        "isna() gives a bool frame; the mean of bools is the fraction True, per column. isna().sum() gives counts, not fractions. df.notna().sum()/len(df) is the fraction PRESENT, the opposite. df.count()/df.shape[1] divides by the number of columns, which is meaningless. "
        "A missing-rate report like this decides which columns you drop, impute or flag.",
        topic="missing", level=2),
    mcq("An `age` column holds whole numbers, but after loading its dtype is float64. What is the most likely reason?",
        ["At least one age is missing",
         "At least one age is written as text",
         "At least one age is above 100",
         "At least one age is a negative number"], 0,
        "Which of these can't be stored in a NumPy int64 column?",
        "NaN is a float, and classic NumPy int64 has no 'missing' value, so one NaN forces the whole column to float64. Text like 'thirty' would make it object, not float. If you need integers with gaps, use the nullable dtype: df['age'].astype('Int64') (capital I) keeps ints and shows <NA>.",
        topic="types", level=2),
    tf("In pandas 2, `s.str.replace('.', '')` treats '.' as a regex that matches any character, so it deletes every character.", False,
        "What is the default for regex= in str.replace in pandas 2?",
        "Since pandas 2.0, str.replace is literal by default (regex=False), so only real dots are removed: 'a.b' becomes 'ab'. str.contains is the opposite: it IS regex by default, so contains('.') matches every non-empty string. "
        "Passing regex= explicitly in both calls makes the code readable and safe across versions.",
        topic="strings", level=2),
    mcq("What is the difference between `df.groupby('city')['sales'].sum()` and `df.groupby('city')[['sales']].sum()`?",
        ["The first returns a Series, the second a one-column DataFrame",
         "The first returns a one-column DataFrame, the second a Series",
         "The first sums only sales, the second sums every column",
         "The first gives one row per city, the second one row in total"], 0,
        "What type does df['sales'] have, and what about df[['sales']]?",
        "['sales'] selects one column, so the result is a Series indexed by city. [['sales']] selects a list of columns, so the result keeps the DataFrame shape with a 'sales' column. The numbers are identical. "
        "It matters downstream: a Series has no .columns, so code that expects a DataFrame (to_csv headers, merge on a named column) behaves differently.",
        topic="groupby", level=2),
    mcq("A dashboard needs ONE row per region with its total revenue. Should you use `agg` or `transform`?",
        ["agg: it returns one row per group",
         "transform: it returns one row per group",
         "transform: it can sum, while agg can't",
         "Either: both return the same shape"], 0,
        "Count the rows you want in the output.",
        "agg reduces each group to one value (GROUP BY), so you get one row per region. transform broadcasts the group's total back onto every ORIGINAL row (a window function, SUM() OVER (PARTITION BY region)); it's the right tool for a per-row column like 'share of region total', not for a summary table. "
        "Rule of thumb: summary table -> agg; new column on the same rows -> transform.",
        topic="groupby-advanced", level=2),
    mcq("You need a report of EVERY customer with their orders, including customers who never ordered (their order columns can be empty). Which join?",
        ["customers.merge(orders, on='cust_id', how='left')",
         "customers.merge(orders, on='cust_id')",
         "customers.merge(orders, on='cust_id', how='right')",
         "pd.concat([customers, orders], axis=1)"], 0,
        "Which table must keep all of its rows?",
        "A left join keeps every row of the left table (customers) and fills the order columns with NaN where there is no match, exactly LEFT JOIN in SQL. The default inner join silently drops customers with no orders. A right join keeps all orders instead. concat(axis=1) glues by row position/index, not by cust_id. "
        "Customers with zero orders are often the most interesting rows (churn), so losing them to an inner join is a real reporting bug.",
        diagram="""
customers        orders           left join
cust  name       cust  amt        cust name amt
1     Ann        1     50         1    Ann  50
2     Bob        1     20         1    Ann  20
3     Cy         3     10         2    Bob  NaN  <- kept
                                  3    Cy   10""",
        topic="merge", level=2),
    fill("Both tables have a `price` column besides the key, so the merge names them price_x and price_y. To name them price_old and price_new instead, pass `____=('_old', '_new')`.",
        "suffixes",
        "The parameter is named after what gets appended to the column names.",
        "merge appends suffixes to overlapping non-key columns; the default is ('_x', '_y'). Choose meaningful suffixes like ('_order', '_catalog') so later code isn't guessing which price is which. "
        "Even better, drop or rename columns you don't need before the merge so there's no clash at all.",
        topic="merge", level=2),
    mcq("You melted a wide table (`id`, `q1`, `q2`) into long rows (`id`, `variable`, `value`). Which call turns it back into one column per quarter?",
        ["long.pivot(index='id', columns='variable', values='value')",
         "long.pivot(index='variable', columns='id', values='value')",
         "long.pivot(index='id', columns='value', values='variable')",
         "long.groupby('id')['value'].sum().reset_index()"], 0,
        "Which column holds the names of the new headers, and which holds the cell contents?",
        "pivot is the inverse of melt: index= becomes the rows, columns= becomes the new column headers and values= fills the cells. Swapping index and columns gives one column per id, and groupby().sum() would add q1 and q2 together. If any (id, variable) pair appears twice, pivot raises; then use pivot_table with an explicit aggfunc.",
        topic="reshape", level=2),
    fill("Complete to name the bins instead of showing intervals: `pd.cut(ages, bins=[0, 18, 60, 100], ____=['kid', 'adult', 'senior'])`.",
        "labels",
        "The names attached to each bin.",
        "labels= gives one name per bin, so you need one label fewer than there are edges (4 edges -> 3 bins -> 3 labels). Without it you get Interval values like (18, 60]. labels=False returns the integer bin number instead. "
        "Named bins make dashboards readable; integer bins are handy as an ordinal model feature.",
        topic="binning", level=2),
    fill("In pandas 2.2, `s.resample('M')` warns that 'M' is deprecated. The month-END alias to use instead is `s.resample('____')`.",
        "ME",
        "Month + End.",
        "pandas 2.2 renamed the month-end alias to 'ME' (and quarter/year end to 'QE'/'YE'); 'M' still works but raises a FutureWarning. 'MS' is month START, which labels each bucket with the 1st of the month. "
        "Pick deliberately: the label you choose becomes the join key when you merge monthly features with other tables.",
        topic="datetime", level=2),
    fill("To keep the same 95/5 class ratio in both splits, call `train_test_split(X, y, test_size=0.2, ____=y)`.",
        "stratify",
        "The parameter is named after sampling within strata (layers).",
        "stratify=y makes each split keep the label proportions. With a 5% positive class and a plain random split, a small test set can end up with very few positives, so the metrics swing wildly from seed to seed. "
        "For time series, don't stratify a random split: split by time instead.",
        topic="ml-prep", level=2),
    tf("`df.drop_duplicates()` keeps the FIRST occurrence of each duplicated row by default.", True,
        "What is the default value of keep=?",
        "keep='first' is the default; keep='last' keeps the latest copy and keep=False drops every copy. If 'latest record wins' (a user updated their email), sort by timestamp and use keep='last' on the key column with subset=. "
        "Remember it returns a new DataFrame: assign the result.",
        topic="duplicates", level=2),
    tf("`isna()` treats `np.inf` as a missing value.", False,
        "Infinity is a perfectly valid float.",
        "isna() flags only NaN, None and NaT (and pd.NA). np.inf is a real float, often produced by dividing by zero (clicks / impressions with 0 impressions). It slips past isna().sum() and then breaks scalers and models. "
        "Convert it explicitly: df.replace([np.inf, -np.inf], np.nan), then handle it like any other missing value.",
        topic="missing", level=3),
    mcq("Before imputing `income` with the training median, a teammate adds `df['income_missing'] = df['income'].isna()`. Why is that often a good idea?",
        ["Whether income was missing may itself help to predict",
         "Whether income was missing makes the median more exact",
         "Whether income was missing is needed to undo the filling",
         "Whether income was missing decides which rows to drop"], 0,
        "After filling with the median, can the model still tell which rows were missing?",
        "Data is often not missing at random: people who leave the income field blank may behave differently, so the blank can correlate with the target. Once you fill the gap with the median, that information is gone unless you keep a 0/1 indicator. The flag doesn't change the filled values; it adds a feature. scikit-learn has this built in: SimpleImputer(add_indicator=True).",
        analogy="Like logging 'field not provided' in an API request instead of silently defaulting it: the absence itself can be the interesting event.",
        topic="missing", level=3),
    tf("With the nullable dtypes ('Int64', 'boolean', 'string'), missing values are `pd.NA`, and `pd.NA == pd.NA` returns True.", False,
        "NA means 'unknown'. Is unknown equal to unknown?",
        "pd.NA follows SQL-style three-valued logic: pd.NA == pd.NA returns <NA>, not True (np.nan == np.nan returns False). Comparisons involving NA propagate NA, so a mask built from an Int64 column can contain <NA>. "
        "As with NaN, test with isna() / pd.isna(), never with ==.",
        topic="types", level=3),
    mcq("You want a flat result table with columns `total_sales` and `avg_qty` per store. Which groupby call gives flat, named columns (no MultiIndex)?",
        ["df.groupby('store').agg(total_sales=('sales', 'sum'), avg_qty=('qty', 'mean'))",
         "df.groupby('store')[['sales', 'qty']].agg({'sales': ['sum'], 'qty': ['mean']})",
         "df.groupby('store')[['sales', 'qty']].agg(['sum', 'mean'])",
         "df.groupby('store').agg('sum', 'mean')"], 0,
        "Which syntax lets you choose the output column names?",
        "Named aggregation, new_name=(column, func), gives exactly one flat column per keyword. A dict of lists or a list of funcs on several columns produces MultiIndex columns like ('sales', 'sum'), which you then have to flatten before to_csv or a merge. agg('sum', 'mean') silently returns only the sums: the extra 'mean' is passed on as an argument, not treated as a second aggregation. "
        "It reads like SELECT SUM(sales) AS total_sales, AVG(qty) AS avg_qty.",
        topic="groupby", level=3),
    mcq("`df['g_mean'] = df.groupby('g')['v'].transform('mean')` where some rows have g = NaN. What do those rows get?",
        ["NaN: they belong to no group",
         "The mean of v over all the NaN-key rows",
         "The mean of v over the whole table",
         "A KeyError: NaN can't be a group key"], 0,
        "What is the default of groupby's dropna=?",
        "With dropna=True (the default), rows with a missing key are left out of every group; transform still returns one value per original row, so those rows get NaN. Pass dropna=False to make NaN its own group. "
        "If you then fillna with this column, rows with a missing category stay unfilled, which is often the bug behind 'why are there still NaNs after group-wise imputation?'.",
        diagram="""
g     v   group     transform('mean')
a     1   a         2.0
NaN   2   (none)    NaN   <- no group
a     3   a         2.0""",
        topic="groupby-advanced", level=3),
    mcq("Sales rows exist only for days a store sold something. You need a row for EVERY (store, day) pair, with 0 where nothing sold. Which approach works?",
        ["stores.merge(days, how='cross'), then left-merge sales and fillna(0)",
         "pd.concat([stores, days], axis=1), then left-merge sales and fillna(0)",
         "sales.merge(stores, on='store', how='inner'), then fillna(0)",
         "sales.merge(days, on='day', how='right'), then fillna(0)"], 0,
        "With 3 stores and 30 days, how many rows should the result have?",
        "how='cross' is a CROSS JOIN: every store paired with every day (3 stores x 30 days = 90 rows). Left-merging the sales onto it keeps every pair, and the unmatched ones get NaN, which you fill with 0. An inner merge keeps only pairs that already exist, and a right merge on day adds a day only when no store at all sold on it, so most zero days stay invisible. concat(axis=1) just puts the two lists side by side. This matters for ML: a rolling 'average daily sales' without the zero days is biased upwards.",
        diagram="""
stores x days (cross)   + left merge sales   fillna(0)
A  d1                   A  d1  5             A  d1  5
A  d2                   A  d2  NaN           A  d2  0
B  d1                   B  d1  NaN           B  d1  0
B  d2                   B  d2  7             B  d2  7""",
        topic="merge", level=3),
    tf("`pd.concat([a, b], join='inner')` keeps only the columns that appear in BOTH frames, instead of the default union filled with NaN.", True,
        "concat's join= controls the OTHER axis.",
        "When stacking rows, join='outer' (the default) keeps the union of columns and fills gaps with NaN (often turning int columns into float). join='inner' keeps only the shared columns. "
        "It's the column-level equivalent of UNION over the common fields; use it when files from different sources have a few extra columns you don't want.",
        topic="concat", level=3),
    mcq("`pd.pivot_table(df, index='store', columns='month', values='qty', aggfunc='sum')` shows NaN for (store B, Mar). Why, and what's the usual fix?",
        ["B has no rows for March; pass fill_value=0 if that means no sales",
         "B has only NaN quantities in March; pass dropna=False to sum them",
         "B has several rows for March; pass aggfunc='mean' to combine them",
         "B has sales that sum to zero in March; pass margins=True to show them"], 0,
        "Which input rows would feed the cell (B, Mar)?",
        "pivot_table builds the grid from all index x column values seen, so any combination with no rows becomes NaN. (Rows that exist but hold only NaN would sum to 0, not NaN.) If absence really means zero (no sales), fill_value=0 fills those cells. If absence means 'unknown' (sensor offline), keep the NaN, because 0 would be a lie. Decide this per business meaning, not per habit.",
        topic="reshape", level=3),
    tf("With `pd.cut(ages, bins=[0, 18, 60], right=False)`, an 18-year-old falls in the bin [18, 60).", True,
        "right=False flips which edge is included.",
        "By default bins are right-closed, (0, 18] and (18, 60], so 18 goes with the kids. right=False makes them left-closed, [0, 18) and [18, 60), so 18 joins the adults. "
        "Edge values like 18, 60 or a price of exactly 100 are common in real data, so pick the convention that matches the business rule ('18 and over').",
        topic="binning", level=3),
    mcq("`t = pd.Timestamp('2024-03-30 12:00', tz='Europe/Berlin')`. Clocks jump forward that night. What are `t + pd.Timedelta(days=1)` and `t + pd.DateOffset(days=1)`?",
        ["13:00 and 12:00: only Timedelta adds exactly 24 hours",
         "12:00 and 13:00: only DateOffset adds exactly 24 hours",
         "12:00 and 12:00: both keep the local time of day",
         "13:00 and 13:00: both add exactly 24 hours"], 0,
        "The day with the clock change is only 23 hours long.",
        "Timedelta is a fixed duration: 24 real hours later, and because the night was only 23 hours long, the wall clock shows 13:00. DateOffset(days=1) means 'same local time tomorrow', 12:00. "
        "For 'one day later' in business logic (send at 9 am tomorrow) use DateOffset; for elapsed durations (24-hour SLA) use Timedelta.",
        diagram="""
30 Mar 12:00 ----- 23 real hours ----> 31 Mar 12:00
                                       (DateOffset)
30 Mar 12:00 ----- 24 real hours ----> 31 Mar 13:00
                                       (Timedelta)""",
        topic="datetime", level=3),
    fill("To make a time-based window exclude the current row (only past rows count), write `s.rolling('7D', closed='____').mean()`.",
        "left",
        "Which end of the window interval should be open?",
        "closed='left' makes the window [t-7D, t): the row at time t is left out, so the feature only sees the past, the same idea as shift(1) before a row-count window. The default for offset windows is closed='right', (t-7D, t], which includes the current row and therefore the label. "
        "SQL analogy: ROWS BETWEEN ... PRECEDING AND 1 PRECEDING instead of AND CURRENT ROW.",
        topic="windows", level=3),
    mcq("For a churn model trained on 2023 events, a teammate adds `df['user_total_spend'] = df.groupby('user')['amount'].transform('sum')` over the whole events table (2023 and 2024). What's wrong?",
        ["Each row's total includes spending that came after it",
         "Each row's total is misaligned, since transform sorts by user",
         "Each row's total leaves out the current purchase",
         "Each row's total is repeated, so agg should be used"], 0,
        "What would this column hold if you computed it live, at the moment of the event?",
        "A whole-history total includes rows after the prediction time (here even 2024), so users who will keep buying get high totals and the model learns 'high total = not churned' from information it won't have when serving. Build point-in-time features: sort by (user, ts) and use groupby('user')['amount'].cumsum() minus the current amount. This is the 'works great offline, fails in production' bug interviewers love.",
        diagram="""
user A:  t1 ---- t2 ---- t3 | ---- t4 (2024)
feature at t2 must see:  t1      (past only)
whole-history sum sees:  t1 t2 t3 t4   <- future""",
        topic="ml-features", level=3),
    mcq("A 5-million-row `city` column holds only 40 distinct strings and uses about 300 MB. What does `df['city'] = df['city'].astype('category')` do?",
        ["Stores each string once, plus a small integer code per row",
         "Stores each string compressed, and unpacks it on every read",
         "Stores one 0/1 column per string, and drops the original",
         "Stores the rows sorted by string, so that repeats are skipped"], 0,
        "How would you store 5 million values if only 40 different ones exist?",
        "A categorical keeps a small array of categories and an int8/int16 code per row, so 5M Python string objects become 5M small integers and memory drops sharply. groupby and value_counts work on the codes, so they get faster too. It only pays off when the number of distinct values is small compared to the row count; for unique IDs it's worse. Remember observed=True when grouping by it.",
        analogy="Like a foreign key to a lookup table (or a database enum): store 'city_id = 3' per row, not the full name.",
        topic="ml-prep", level=3),
    mcq("Each click event needs the user's latest profile snapshot taken AT OR BEFORE the click. You use `pd.merge_asof(clicks, snapshots, on='ts', by='user')`. Which statement is right?",
        ["By default it takes the last snapshot at or before the click",
         "By default it takes the nearest snapshot on either side",
         "By default it takes the first snapshot at or after the click",
         "By default it takes all snapshots at or before the click"], 0,
        "As-of = 'as known at that moment'.",
        "merge_asof is a point-in-time join: for each left row it takes the last right row whose key is <= the left key (direction='backward', the default), so no future data leaks in. 'forward' and 'nearest' can pick a snapshot from after the click, which is future leakage. Both inputs must be sorted on the on= key, or it raises ValueError ('keys must be sorted'). Pass allow_exact_matches=False if a snapshot written at the same timestamp might already include the click's outcome.",
        diagram="""
snapshots:  s1(t=1)        s2(t=5)        s3(t=9)
clicks:            c(t=4)         c(t=7)
backward:   c@4 -> s1        c@7 -> s2   (past only)
forward:    c@4 -> s2        c@7 -> s3   (future!)""",
        topic="merge", level=4),
    mcq("With scikit-learn 1.6's `TargetEncoder`, why does `enc.fit_transform(X_train, y_train)` give DIFFERENT training values than `enc.fit(X_train, y_train).transform(X_train)`?",
        ["fit_transform encodes each row with means from the other folds",
         "fit_transform adds random noise to each category's mean",
         "fit_transform encodes each row without smoothing its mean",
         "fit_transform learns its means from a sample of the rows"], 0,
        "What would a row's encoding contain if it were computed from data including its own label?",
        "fit().transform() on the training rows encodes each row with means that include its OWN target, which leaks the label and lets the model overfit rare categories. fit_transform uses internal cross-fitting (cv=5): each row gets means learned without its own fold, so its label never enters its feature. The stored full-train means (smoothed towards the global mean) are used by transform on validation, test and serving data. So always call fit_transform on train and transform on everything else; calling fit(...).transform(train) quietly brings the leak back.",
        diagram="""
train folds: [F1][F2][F3][F4][F5]
rows in F1 encoded with means from F2..F5
rows in F2 encoded with means from F1,F3..F5
...
test rows encoded with means from ALL train""",
        topic="ml-features", level=4),
    tf("`TimeSeriesSplit(n_splits=2, gap=2)` on 10 time-ordered rows gives a first fold that trains on rows 0-1 and tests on rows 4-6, skipping rows 2-3.", True,
        "gap= removes rows between the end of train and the start of test.",
        "The test blocks are fixed (rows 4-6, then 7-9). Without a gap the first fold trains on rows 0-3, right up to the test rows; gap=2 removes the 2 training rows just before the test block, so train ends at row 1. "
        "Use a gap at least as long as the label horizon (for 'churn in the next 30 days', 30 days of rows), otherwise the last training labels overlap the test period and the validation score is too optimistic.",
        topic="ml-features", level=4),
    mcq("You fit quartile edges on train with `_, edges = pd.qcut(train['income'], 4, retbins=True)`, then apply `pd.cut(test['income'], edges)`. Some test rows come back NaN. Why, and what's the fix?",
        ["They lie outside the train range; make the outer edges -inf and inf",
         "They lie exactly on an inner edge; pass right=False to pd.cut",
         "They need quartiles of their own; call pd.qcut on the test set",
         "They need the edges as integers; round the edges before pd.cut"], 0,
        "Where do the first and the last number in edges come from?",
        "qcut's outer edges are the training min and max, so a test value below or above them belongs to no bin and becomes NaN. Setting edges[0] = -np.inf and edges[-1] = np.inf keeps the train-fitted inner cut points and catches every value. A value on an inner edge does get a bin. Re-running qcut on test is the leakage bug: test would get its own quartiles and bin 3 would mean different incomes in train and test. With the original edges, even a test value equal to the training minimum gets NaN, because pd.cut leaves the lowest edge out unless you pass include_lowest=True.",
        diagram="""
train edges:  min      q1     q2     q3      max
               |------|------|------|-------|
test value: x (below min)            y (above max) -> NaN
fixed:      -inf ----|------|------|------ +inf""",
        topic="binning", level=4),
    mcq("A log stores local Berlin times without a timezone. `pd.Series(times).dt.tz_localize('Europe/Berlin')` raises on '2024-03-31 02:30'. Why?",
        ["That local time was skipped when the clocks went forward",
         "That local time came twice when the clocks went back",
         "That local time has no seconds, so it can't be parsed",
         "That local time must be converted to UTC before localizing"], 0,
        "What happens to the clock on the last Sunday of March in Europe?",
        "On the spring-forward night the clocks jump from 02:00 to 03:00, so 02:30 doesn't exist and tz_localize raises NonExistentTimeError. In October 02:30 happens twice, which raises AmbiguousTimeError instead (the tempting wrong answer). Options: nonexistent='shift_forward', ambiguous='infer' or 'NaT'. The real fix is upstream: have services log UTC (or an offset), and convert to local time only for display.",
        topic="datetime", level=4),
    mcq("`df['r'] = df.groupby('user')['v'].rolling(3, min_periods=1).mean()` raises TypeError ('incompatible index'). What's going on?",
        ["The result is indexed by (user, row), not by df's plain index",
         "The result is one row per user, not one row per row of df",
         "The result has lost its first rows, which would have been NaN",
         "The result is a DataFrame, which can't become a single column"], 0,
        "Print the index of the rolling result.",
        "groupby().rolling() prepends the group key as an extra index level, so the result's MultiIndex (user, row) can't be aligned onto df's plain index. Either .reset_index(level=0, drop=True) before assigning (alignment then works on the original row labels), or use groupby('user')['v'].transform(lambda s: s.rolling(3, min_periods=1).mean()), which returns df's index directly. "
        "Assigning via .values instead 'works' but silently misaligns rows when df isn't sorted by user, which is a far worse bug.",
        analogy="Like a SQL window query that returns (user_id, row_id, value): you join it back on row_id, not by position.",
        topic="windows", level=4),
    mcq("A `country_code` column loaded with `pd.read_csv` shows NaN for every Namibia row, even though the file contains 'NA'. What happened?",
        ["read_csv reads 'NA' as missing by default",
         "read_csv reads 2-letter strings as missing",
         "read_csv reads unknown codes as missing",
         "read_csv reads words in capitals as missing"], 0,
        "Which strings does read_csv treat specially out of the box?",
        "read_csv converts a built-in list of tokens to NaN by default: '', 'NA', 'N/A', 'n/a', 'NULL', 'null', 'None', 'nan' and more. That's handy for messy exports but destroys real values like Namibia's ISO code or a product named 'None'. keep_default_na=False plus na_values=[''] (or a per-column dict) gives you control. "
        "Note the contrast: in a Series you build yourself, the string 'n/a' is NOT missing; only read_csv converts it.",
        analogy="Like a JSON parser that maps the string \"null\" to null: convenient until a user is really called Null.",
        topic="missing", level=4),
    mcq("In `for _, row in df.iterrows(): ids.append(row['user_id'])`, the int `user_id` values come out as 1.0, 2.0... because df also has a float column. Why?",
        ["Each row becomes one Series, which has a single dtype",
         "Each row becomes a dict, which turns numbers into floats",
         "Each append turns the value into a Python float",
         "Each int column is stored as float once df has a float column"], 0,
        "What type of object is row?",
        "Each row from iterrows is a Series, and a Series needs a common dtype, so ints next to floats become float64 (next to strings, everything becomes object). Large IDs can even lose precision above 2**53. itertuples keeps each column's type and is much faster. "
        "Best of all, avoid the loop: ids = df['user_id'].tolist() or a vectorised column expression.",
        topic="ml-prep", level=4),
    mcq("A date column mixes '2024-01-05' and '05/02/2024'. `pd.to_datetime(s, format='mixed')` parses without error. Why is that risky?",
        ["Ambiguous dates are read month-first without a warning",
         "Ambiguous dates are read day-first without a warning",
         "Ambiguous dates are turned into NaT without a warning",
         "Ambiguous dates are moved to UTC without a warning"], 0,
        "When every row may follow its own rule, who decides day vs month?",
        "format='mixed' tells pandas to guess each element separately: flexible, slower, and silent about ambiguity. '05/02/2024' is read month-first unless you also pass dayfirst=True, and a file that mixes US and EU styles comes out half wrong with no error. "
        "Safer: find out which source produced which style, parse each group with an explicit format=, and check the min/max dates and the share of NaT afterwards.",
        topic="types", level=4),
    # ---- round 3 pass 2: conceptual mcq/tf/fill
    mcq("A customers table has blanks in `email` and in other columns too. You want only the rows that HAVE an email, without dropping rows just because some other column is empty. Which line?",
        ["df = df.dropna(subset=['email'])",
         "df = df.dropna()",
         "df = df.dropna(axis='columns')",
         "df = df['email'].dropna()"], 0,
        "Which line keeps a row that has an email but no phone number, with all its columns?",
        "subset= tells dropna to look only at email, so a blank phone number doesn't cost you the row. Plain dropna() drops a row if ANY column is missing, which on wide real-world tables can delete most of the data. axis='columns' drops whole columns that have a gap, email included, and df['email'].dropna() returns just the email column (a Series), throwing the other columns away. Print len(df) before and after every dropna in a pipeline; a silent 60% row loss is a common way to get a biased training set.",
        topic="missing", level=1),
    mcq("Which call tells you how many times each country appears in `df['country']`?",
        ["df['country'].value_counts()",
         "df['country'].drop_duplicates()",
         "df['country'].nunique()",
         "df['country'].count()"], 0,
        "You want one number PER country.",
        "value_counts() returns each distinct value with its count, most frequent first. drop_duplicates() keeps the first copy of each value without counts, nunique() gives only HOW MANY distinct values there are (one number), and count() gives the number of non-missing cells in the whole column. value_counts is usually the first thing you run on a category column: it exposes typos ('India' vs 'india'), placeholder values ('unknown') and class imbalance.",
        topic="duplicates", level=1),
    fill("To turn a column of whole-number strings like '42' into real integers, write `df['age'] = df['age'].____(int)`.",
        "astype",
        "'As type' int.",
        "astype converts a column to the dtype you name: astype(int), astype(float), astype('category'). Until you convert, '42' + '1' concatenates to '421' and sorting puts '100' before '9'. "
        "astype raises ValueError on a single bad value like 'n/a'; for dirty data use pd.to_numeric(s, errors='coerce') instead.",
        topic="types", level=1),
    mcq("Which line flags the rows whose email ends with '@gmail.com'?",
        ["df['email'].str.endswith('@gmail.com')",
         "df['email'].endswith('@gmail.com')",
         "df['email'] == '@gmail.com'",
         "df['email'].str.contains('@gmail.com$', regex=False)"], 0,
        "String methods on a column live behind an accessor.",
        "The .str accessor runs endswith on every value and returns a True/False mask you can filter with. Without .str you get AttributeError, because a Series is not a string. == compares the WHOLE value, so it only matches an email that is literally '@gmail.com'. With regex=False the '$' is searched for as a literal character, so contains finds nothing. Like LIKE '%@gmail.com' in SQL.",
        topic="strings", level=1),
    tf("`g = df.groupby('city')` on its own already computes the totals for every city.", False,
        "What do you see if you print g?",
        "groupby only plans the split: it returns a GroupBy object (printed as <pandas.core.groupby...>) and computes nothing until you call an aggregation such as g['sales'].sum() or g.size(). "
        "That's why you can build g once and ask it several questions. A beginner bug is printing g and thinking the grouping failed.",
        analogy="Like building a SQL query object in an ORM: nothing runs until you call .all() or .first().",
        topic="groupby", level=1),
    mcq("`orders` and `customers` share a `cust_id` column. What does `orders.merge(customers, on='cust_id')` (the default inner join) return?",
        ["Only rows whose cust_id is in both tables",
         "Every order, with NaN where no customer matches",
         "Every customer, with NaN where no order matches",
         "All orders, followed by all customers below them"], 0,
        "The default join type is the same as a plain SQL JOIN.",
        "An inner join keeps only the keys that match on both sides: orders with an unknown customer and customers with no orders both disappear. 'Every order' is how='left', 'every customer' would be how='right' here, and stacking rows is pd.concat. "
        "Compare len(orders) with the merged length: if rows went missing, you have orphan keys you probably want to investigate.",
        diagram="""
orders.cust_id    customers.cust_id
   1  2  7            1  2  3
        \\  inner join  /
           1  2          <- only keys in both
(7 = orphan order, 3 = customer with no orders: both dropped)""",
        topic="merge", level=1),
    mcq("Your manager wants an Excel-style summary: one row per region, one column per product, total sales in each cell. Which call builds it?",
        ["df.pivot_table(index='region', columns='product', values='sales', aggfunc='sum')",
         "df.pivot_table(index='product', columns='region', values='sales', aggfunc='sum')",
         "df.melt(id_vars='region', value_vars='product', value_name='sales')",
         "df.groupby(['region', 'product'], as_index=False)['sales'].sum()"], 0,
        "Check what ends up as rows and what ends up as columns.",
        "pivot_table groups by region AND product, sums the sales of each pair, and spreads the products out as columns. Swapping index and columns gives one row per product. groupby(['region', 'product']) computes the same totals but leaves them in long form, one row per pair. melt goes the other way (wide to long). Add fill_value=0 if a missing (region, product) pair really means 'no sales'.",
        analogy="Exactly Excel's PivotTable: region in Rows, product in Columns, Sum of sales in Values.",
        topic="reshape", level=1),
    tf("`pd.cut(ages, bins=[0, 18, 60, 100])` creates 4 bins, one per number in the list.", False,
        "The numbers are fences. How many gaps do 4 fences make?",
        "The list holds bin EDGES, so 4 edges make 3 bins: (0, 18], (18, 60] and (60, 100]. That's why labels= needs one name fewer than the number of edges, and passing 4 labels raises ValueError. "
        "Note the edges are right-inclusive by default: 18 goes into the first bin.",
        diagram="""
edges:   0 ------ 18 ------ 60 ------ 100
bins:     (0, 18]   (18, 60]   (60, 100]
          bin 0      bin 1      bin 2     -> 4 edges, 3 bins""",
        topic="binning", level=1),
    mcq("A `date` column holds text like '9/1/2024' and '10/1/2024'. Why does `df.sort_values('date')` put October before September?",
        ["The dates are strings, so they sort character by character",
         "The dates are read day-first, so both fall in January",
         "The dates are sorted newest first unless you say otherwise",
         "The dates are sorted by day, since the month is the same"], 0,
        "What dtype does the column have before you parse it?",
        "As object (text) the values sort alphabetically, so '10/1/2024' < '9/1/2024' because '1' < '9'. The same thing breaks min(), max() and date ranges. After pd.to_datetime the column becomes datetime64 and sorts by real time. ISO strings like '2024-09-01' happen to sort correctly even as text, which is one reason APIs and logs should use ISO 8601.",
        diagram="""
as text:      '10/1/2024'  <  '9/1/2024'    ('1' < '9')
as datetime:  2024-09-01   <  2024-10-01    (real order)""",
        topic="datetime", level=1),
    fill("For a 7-day moving average of a daily sales Series, write `s.____(7).mean()`.",
        "rolling",
        "The window rolls forward one row at a time.",
        "rolling(7) creates a sliding window over the last 7 rows, and .mean() averages each window. The first 6 results are NaN because those windows aren't full yet (change that with min_periods). "
        "Moving averages smooth out day-to-day noise in dashboards and are a common time-series feature.",
        topic="windows", level=1),
    mcq("An `income` column has missing values and a few billionaires. Why do many people impute it with the median rather than the mean?",
        ["A few huge incomes barely move the median",
         "A few huge incomes push the median up",
         "The mean can't be computed with gaps in the data",
         "The mean falls to zero when values are missing"], 0,
        "One value of 10^9 in a column of 50,000s: what happens to each statistic?",
        "The mean is pulled toward outliers: one billionaire among a thousand normal earners can double it, so every imputed row gets an unrealistically high income. The median is the middle value and barely moves. "
        "mean() skips NaN, so it can be computed, and fillna takes any value you give it. "
        "Whichever you choose, compute it on the training split only and reuse that number for test and serving data.",
        topic="missing", level=2),
    tf("`df.duplicated(subset=['email'])` marks a row as a duplicate when its email appeared in an earlier row, even if the name or other columns differ.", True,
        "subset= decides which columns define 'the same'.",
        "With subset, only the listed columns are compared, so two rows with the same email but different names count as duplicates (the first one is kept as the original by default). Without subset, ALL columns must match. "
        "This is how you enforce a business key ('one account per email') rather than exact-row equality, the same idea as a UNIQUE constraint on one column.",
        topic="duplicates", level=2),
    mcq("`pd.to_numeric(pd.Series(['1,200', '350']), errors='coerce')` returns `[NaN, 350.0]`. Why, and what's the usual fix?",
        ["The comma makes it invalid text; remove commas first",
         "The comma makes it a list; take its first element first",
         "The value is above 1,000; convert it to float first",
         "The value was rounded down; pass errors='raise' instead"], 0,
        "What does float('1,200') do in plain Python?",
        "to_numeric accepts plain numeric text only. The thousands separator makes the string invalid, and errors='coerce' converts anything invalid into NaN without telling you. Remove the separator first (s.str.replace(',', '')), or let read_csv handle it with thousands=','. This is the danger of coerce: one formatting convention can silently turn real values into missing ones. Compare isna().sum() before and after the conversion.",
        code="import pandas as pd\ns = pd.Series(['1,200', '350'])\nprint(pd.to_numeric(s, errors='coerce').tolist())",
        topic="types", level=2),
    fill("To keep all the order rows of customers who have more than 5 orders (SQL HAVING, but returning the detail rows), write `df.groupby('cust').____(lambda d: len(d) > 5)`.",
        "filter",
        "It keeps or drops whole groups.",
        "groupby().filter calls the function once per group with that group's rows. Groups where it returns True keep all their original rows, and the others vanish. The result has the same columns and original index as df, unlike agg, which returns one row per group. "
        "For a simple count condition, df[df.groupby('cust')['cust'].transform('size') > 5] does the same and is faster on many small groups.",
        topic="groupby", level=2),
    mcq("Order rows must pick up the price that was valid for that product ON that date. The `prices` table has one row per (product_id, date). Which merge?",
        ["orders.merge(prices, on=['product_id', 'date'], how='left')",
         "orders.merge(prices, on='product_id', how='left')",
         "orders.merge(prices, on='date', how='left')",
         "pd.concat([orders, prices], axis=1)"], 0,
        "What uniquely identifies a row in prices?",
        "The key of the prices table is the pair (product_id, date), so you join on both columns, like SQL's ON o.product_id = p.product_id AND o.date = p.date. Joining on product_id alone matches every order with every historical price of that product and multiplies the rows. "
        "concat(axis=1) glues by row position, not by key. Add validate='many_to_one' to make pandas raise if prices ever gets duplicate keys.",
        analogy="A composite primary key in SQL: the join must use all columns of the key, not just one.",
        topic="merge", level=2),
    tf("`pd.concat({'jan': df_jan, 'feb': df_feb})` stacks the two frames and uses the dict keys as an outer index level, so you can tell which month each row came from.", True,
        "A dict passed to concat is treated like keys= plus a list.",
        "Passing a dict is shorthand for pd.concat([df_jan, df_feb], keys=['jan', 'feb']): the result has a MultiIndex like ('jan', 0), ('feb', 0). reset_index(level=0) turns that outer level into a normal 'month' column. "
        "Handy when loading one file per day or region: you keep the source as data instead of losing it.",
        code="import pandas as pd\nr = pd.concat({'jan': pd.DataFrame({'v': [1]}), 'feb': pd.DataFrame({'v': [2]})})\nprint(r.index.tolist())",
        topic="concat", level=2),
    mcq("A `tags` column holds Python lists like ['sale', 'new']. You need one row per tag so you can count tags with value_counts. Which call?",
        ["df.explode('tags')",
         "df.stack('tags')",
         "df.melt(id_vars='tags')",
         "df['tags'].str.split(',')"], 0,
        "Each list has to become several rows, with the other columns repeated.",
        "explode turns each element of a list-like cell into its own row, repeating the other columns and keeping the original index label (so you can group back later). melt works on columns, not on lists inside cells, and str.split is for text, not lists that already exist. "
        "JSON from APIs often arrives with list fields like this; explode is the pandas version of UNNEST in SQL.",
        diagram="""
id  tags               id  tags
1   ['sale', 'new']    1   sale
2   ['old']       ->   1   new
                       2   old""",
        topic="reshape", level=2),
    mcq("Orders span 2023 and 2024. You want total sales per calendar month. What's wrong with `df.groupby(df['ts'].dt.month)['sales'].sum()`?",
        ["January 2023 and January 2024 land in the same group",
         "January becomes month 0, so every month is shifted",
         "Months without any orders are given the previous total",
         "Months are sorted by name, so April comes before January"], 0,
        "How many distinct values can dt.month take?",
        "dt.month extracts the month number only (1-12), so every year's January is summed together into one row: 12 groups at most. df['ts'].dt.to_period('M') keeps year and month (2023-01, 2024-01), as does resample('MS') on a DatetimeIndex. The month-of-year number is still a useful seasonality FEATURE; it's just the wrong key for a timeline.",
        topic="datetime", level=2),
    fill("Since pandas 2.0, get_dummies makes True/False columns. To get 0/1 integers instead, call `pd.get_dummies(df, columns=['city'], ____=int)`.",
        "dtype",
        "The same keyword you'd use to choose a column type anywhere else.",
        "dtype=int (or 'uint8', float) sets the type of the dummy columns. Bool columns work in scikit-learn, but some libraries, CSV consumers and older code expect 0/1 numbers, and code written for pandas 1.x assumed uint8. "
        "columns= limits encoding to the listed columns; without it every object/category column is encoded.",
        topic="ml-prep", level=2),
    mcq("Which of these features is safe to compute on the FULL dataset before the train/test split?",
        ["Each price divided by the quantity beside it",
         "Each price minus the mean of the price column",
         "Each price's rank within the price column",
         "Each price divided by the highest price"], 0,
        "Imagine adding 100 new rows. Which feature keeps its old values?",
        "A row-wise formula uses only values from the same row, so it is the same before or after the split and leaks nothing. The other three use a statistic of the whole column (mean, rank, max), which includes test rows: these must be fitted on train and then applied to test. "
        "A useful rule: if the feature needs .mean(), .max(), .quantile(), rank or a groupby over rows, it's a fitted transformation.",
        topic="ml-features", level=2),
    mcq("An old notebook uses `df['v'].fillna(method='ffill')`. What happens in pandas 2.2?",
        ["It still fills, but gives a FutureWarning",
         "It still fills, and gives no warning",
         "It raises a TypeError about method=",
         "It fills with the word 'ffill' instead"], 0,
        "Deprecated and removed are two different stages.",
        "In pandas 2.1+ fillna(method='ffill'/'bfill') still works but gives a FutureWarning, and pandas 3.0 removes the argument. The dedicated methods, df['v'].ffill() and bfill(), do the same thing (with limit= if you need it). Treat FutureWarnings in a training pipeline as bugs to fix now: when the library is upgraded in the serving image, the same code starts failing or changing results.",
        topic="missing", level=3),
    tf("For a column of strings '1', '?', '3', `s.replace('?', np.nan)` leaves the column as object dtype, still holding the strings '1' and '3'.", True,
        "replace swaps values; does it parse the others?",
        "replace only swaps '?' for NaN. The remaining values are still text, so the column stays object and s.sum() would concatenate strings. You still need pd.to_numeric(s) (or astype(float)) afterwards. "
        "In one step: pd.to_numeric(s, errors='coerce') turns '?' into NaN and parses the rest, or use read_csv(na_values=['?']) at load time.",
        code="import pandas as pd\nimport numpy as np\ns = pd.Series(['1', '?', '3']).replace('?', np.nan)\nprint(s.dtype, pd.to_numeric(s).dtype)",
        topic="types", level=3),
    mcq("You need total sales per user per WEEK from a table with a `ts` datetime column (not the index). Which line does it?",
        ["df.groupby(['user', pd.Grouper(key='ts', freq='W')])['sales'].sum()",
         "df.groupby(['user', df['ts'].dt.isocalendar().week])['sales'].sum()",
         "df.resample('W')['sales'].sum()",
         "df.groupby('user')['sales'].rolling(7).sum()"], 0,
        "Is week 1 of 2023 kept apart from week 1 of 2024, and is each user kept apart?",
        "pd.Grouper(key='ts', freq='W') buckets the timestamps into real calendar weeks (labelled by the week's end date) and combines with other keys like 'user'. The ISO week number repeats every year, so week 1 of 2023 and week 1 of 2024 would merge. resample needs a DatetimeIndex (or on='ts') and doesn't split by user, and rolling(7) gives a trailing 7-row sum per row, not weekly totals. "
        "SQL equivalent: GROUP BY user, date_trunc('week', ts).",
        topic="groupby", level=3),
    mcq("What does `df.groupby('city').ngroup()` give you?",
        ["The number of the group that each row belongs to",
         "The number of rows in the group each row belongs to",
         "The number of each row within its own group, from 0",
         "The number of groups in total, as a single integer"], 0,
        "ngroup returns one integer per row. Would two rows of the same city get the same one?",
        "ngroup labels each row with the id of its group (0, 1, 2... in sorted key order), so all rows of a city share an id, like a dense rank of the key. cumcount is the one that numbers rows WITHIN each group, transform('size') gives the group's size on each row, and ngroups is the number of groups. Useful for turning a composite key (city, store) into one compact integer id, or as the groups= argument for GroupKFold.",
        analogy="SQL: DENSE_RANK() OVER (ORDER BY city) - 1.",
        code="import pandas as pd\ndf = pd.DataFrame({'city': ['Pune', 'Goa', 'Pune']})\nprint(df.groupby('city').ngroup().tolist())",
        topic="groupby-advanced", level=3),
    tf("Merging on a float key is safe: a left key computed as 0.1 + 0.2 will match a right key stored as 0.3.", False,
        "Is 0.1 + 0.2 == 0.3 in floating point?",
        "merge matches keys by exact equality, and 0.1 + 0.2 is 0.30000000000000004, so the rows silently fail to match (NaN after a left join). Prices, coordinates and ratios used as keys break this way. "
        "Join on integers instead: cents rather than rupees, rounded or binned coordinates, or a string id. If you must match nearby values, merge_asof with tolerance= is the tool.",
        code="import pandas as pd\na = pd.DataFrame({'k': [0.1 + 0.2], 'x': [1]})\nb = pd.DataFrame({'k': [0.3], 'y': [2]})\nprint(len(a.merge(b, on='k')))",
        topic="merge", level=3),
    fill("Naive timestamps from a log are known to be UTC. To attach that zone WITHOUT shifting the clock time, write `s.dt.____('UTC')`.",
        "tz_localize",
        "Make a naive time 'local' to a zone.",
        "tz_localize declares which zone a naive timestamp is already in, and the wall-clock value stays the same. tz_convert is for timestamps that already have a zone: it changes the displayed time to another zone and keeps the instant. "
        "Calling tz_convert on naive data raises TypeError, and localizing to the wrong zone shifts every event by hours without any error.",
        topic="datetime", level=3),
    mcq("On Python 3.13, `pd.Series(['C++', 'C#', 'Java']).str.contains('C++')` returns [True, True, False]. Why does 'C#' match?",
        ["As a regex, 'C++' means one or more C",
         "As a regex, 'C++' means C and any symbol",
         "contains drops punctuation before comparing",
         "contains compares only the first character"], 0,
        "In a regex, what does + mean after a character?",
        "str.contains is regex by default. Python 3.11+ reads 'C++' as a possessive 'C+' (one or more C), so any string with a C in it matches, including 'C#'. Older Pythons rejected the pattern with 'multiple repeat'. Either way you didn't search for the text C++. regex=False (or re.escape(term)) is a must whenever the pattern comes from user input or data, both for correctness and to avoid regex injection.",
        code="import pandas as pd\ns = pd.Series(['C++', 'C#', 'Java'])\nprint(s.str.contains('C++').tolist())",
        topic="strings", level=3),
    mcq("A 40 GB CSV doesn't fit in memory. You read it with `chunksize=1_000_000` and need the overall mean of `amount`. What's correct?",
        ["Add up each chunk's sum and count, then divide at the end",
         "Add up each chunk's mean, then divide by the number of chunks",
         "Take the mean of the first chunk as a random sample",
         "Average the running mean with each new chunk's mean"], 0,
        "What if the last chunk is much smaller than the others?",
        "A mean of means is only right when every chunk has the same number of non-missing values. Summing sum() and count() per chunk and dividing at the end is exact, and it's the same map-reduce idea behind distributed aggregations. Averaging a running mean with each new chunk's mean gives the last chunk half of all the weight. The first chunk is just the top of the file, often sorted by date or id, so it's not a random sample. Also pass usecols= and compact dtypes so each chunk is cheaper.",
        diagram="""
chunk 1: sum=500, n=100  \\
chunk 2: sum=900, n=300   >  mean = (500+900+40)/(100+300+10)
chunk 3: sum= 40, n= 10  /        = 3.51  (exact)
mean of means = (5.0 + 3.0 + 4.0)/3 = 4.0   (wrong)""",
        analogy="Like combining partial results from shards: each returns SUM and COUNT, never just AVG.",
        topic="ml-prep", level=3),
    tf("`s.ewm(span=3).mean()` gives the same result as `s.ewm(alpha=0.5).mean()`, because span N means alpha = 2 / (N + 1).", True,
        "Plug N = 3 into the formula.",
        "span, com, halflife and alpha are different ways to set the same decay. span=N gives alpha = 2/(N+1), so span=3 is alpha=0.5. A span of N roughly matches the 'centre of mass' of an N-period simple moving average, which is why traders talk about a '20-day EMA'. "
        "Set only one of them, and use the same one at training and serving time.",
        code="import pandas as pd\ns = pd.Series([0.0, 10.0, 10.0, 4.0])\nprint(s.ewm(span=3).mean().equals(s.ewm(alpha=0.5).mean()))",
        topic="windows", level=3),
    mcq("You count-encode `city` (replace it with how often it appears). How should the test set and serving requests be encoded?",
        ["Map them with the counts from the training set",
         "Map them with new counts from the test set",
         "Map them with counts from train and test together",
         "Map them with a count of 1 for every city"], 0,
        "Counts are a statistic of the data, just like a mean.",
        "Count (frequency) encoding is a fitted mapping: counts = train['city'].value_counts(). Recomputing it on test changes what the number means (a test set is smaller, so all counts shrink), and including test rows leaks their distribution into training. Fit on train, then test['city'].map(counts).fillna(0), so a city never seen in training gets 0. At serving time a single request would get count 1 for everything if you recomputed, which shows why the mapping must be saved with the model.",
        topic="ml-features", level=3),
    mcq("To fill missing `age`, a teammate fits an IterativeImputer on all columns of the training table, INCLUDING the target `churned`. Offline AUC jumps. What's the problem?",
        ["The filled-in ages are partly predicted from the label",
         "The filled-in ages are partly predicted from test rows",
         "The filled-in ages are less exact with more columns",
         "The filled-in ages are rounded to 0 or 1 like the target"], 0,
        "Which of those columns won't exist at prediction time?",
        "Fitting on train only stops leakage from TEST rows, but not from the label itself. If churned helps predict age, the filled-in ages of churners differ systematically, so the model reads the answer back out of a feature. In production the label doesn't exist, so the imputation (and the AUC) can't be reproduced. "
        "Keep y out of every preprocessing step: put the imputer inside a Pipeline that only sees X.",
        topic="missing", level=4),
    tf("`pd.to_numeric(s, downcast='float')` only switches to float32 when every value can be stored in float32 exactly.", False,
        "Is 0.1 exactly representable in float32? Check what pandas does.",
        "pandas downcasts when the float32 values are approximately equal to the originals (a closeness check, not exact equality). [0.1, 0.5] becomes float32 and 0.1 is stored as 0.10000000149. A large value like 16777217.0, where the error is big enough to fail the check, stays float64. "
        "For features that's usually fine, but don't downcast ids, money or anything you later compare with == or use as a join key.",
        code="import pandas as pd\nx = pd.to_numeric(pd.Series([0.1, 0.5]), downcast='float')\nprint(x.dtype, float(x[0]))",
        topic="types", level=4),
    mcq("In pandas 2.2, `df.groupby('g').apply(lambda d: d.sum())` emits a DeprecationWarning about grouping columns. What's changing, and how do you write it so it behaves the same in 2.2 and 3.0?",
        ["apply will stop passing 'g' to the function; use include_groups=False",
         "apply will stop working on groupby; use a loop over the groups",
         "apply will stop sorting the group keys; use sort=True in groupby",
         "apply will stop accepting lambdas; use a named function instead"], 0,
        "Print d.columns inside the function.",
        "In 2.2 each sub-frame given to apply still contains the key column, so d.sum() also 'sums' g (concatenating strings or adding ids). That's deprecated: pandas 3.0 drops the grouping columns from what apply sees. include_groups=False opts into the new behaviour today, and df.groupby('g')[['v']].apply(f) makes it explicit. "
        "Ideally replace apply with agg/transform: they never include the key and run in compiled code.",
        code="import pandas as pd\ndf = pd.DataFrame({'g': ['a', 'a', 'b'], 'v': [1, 2, 3]})\nprint(df.groupby('g').apply(lambda d: d.sum()))",
        topic="groupby-advanced", level=4),
    mcq("Before running a merge on two big tables, how can you compute EXACTLY how many rows an inner join on `k` will return?",
        ["(a['k'].value_counts() * b['k'].value_counts()).sum()",
         "a['k'].isin(b['k']).sum() * b['k'].isin(a['k']).sum()",
         "a['k'].isin(b['k']).sum()",
         "len(a) * len(b)"], 0,
        "If a key appears 3 times on the left and twice on the right, how many rows does it produce?",
        "For every key value, the inner join produces left_count x right_count rows. Multiplying the two value_counts Series aligns them by key (keys missing on one side become NaN and are skipped by sum), so the sum is the exact output size. len(a) * len(b) is a cross join, a['k'].isin(b['k']).sum() counts a's matching rows once each, and multiplying the two isin counts pairs up rows with different keys. Running this first catches a many-to-many blow-up before it eats all the RAM of a notebook server.",
        diagram="""
key   count in a   count in b   rows
 1        3      x     2      =  6
 2        1      x     3      =  3
 3        1         (none)       0
 4     (none)          1         0
                       total  =  9""",
        code="import pandas as pd\na = pd.DataFrame({'k': [1, 1, 1, 2, 3]})\nb = pd.DataFrame({'k': [1, 1, 2, 2, 2, 4]})",
        topic="merge", level=4),
    tf("In pandas 2.2, `pd.to_datetime('2300-01-01')` raises OutOfBoundsDatetime, even though `pd.Timestamp('2300-01-01')` works.", True,
        "What range can a nanosecond int64 cover?",
        "to_datetime parses into datetime64[ns], and 64-bit nanoseconds only cover about 1677-09-21 to 2262-04-11. Since pandas 2.0, Timestamp and datetime64 arrays can use coarser units (s, ms, us), so pd.Timestamp('2300-01-01') is created with unit 's'. to_datetime on strings still targets ns in 2.2 (pandas 3.0 infers the unit instead). "
        "Placeholder dates like '9999-12-31' for 'no end date' hit this. Either replace them with NaT before parsing, or build second-resolution arrays explicitly.",
        topic="datetime", level=4),
    mcq("Which statement about NULL/NaN group keys is correct when comparing SQL with pandas 2.2?",
        ["SQL keeps NULL keys as one group; pandas drops them by default",
         "SQL drops NULL keys by default; pandas keeps them as one group",
         "SQL and pandas both keep NULL keys as one group by default",
         "SQL and pandas both drop NULL keys from the groups by default"], 0,
        "Run SELECT k, COUNT(*) ... GROUP BY k on a table with NULLs in your head.",
        "In SQL, NULL never equals NULL in a WHERE or JOIN, yet GROUP BY treats all NULLs as one group, so the counts add up to the table size. pandas groupby silently drops rows whose key is missing unless you pass dropna=False. "
        "Porting a SQL report to pandas, the per-group totals can stop adding up to the grand total with no error. Pass dropna=False, or fillna('unknown') on the key first.",
        diagram="""
k     v       SQL GROUP BY k      pandas groupby('k')
a     1       a     -> 1          a -> 1
NULL  2       NULL  -> 5          (rows dropped)
NULL  3       total =  6          total = 1""",
        analogy="Mirror image of the merge rule: pandas joins NaN to NaN (SQL doesn't), but drops NaN groups (SQL keeps them).",
        topic="groupby", level=4),
    tf("For a fixed window size, `s.rolling(3, closed='left').mean()` gives the same result as `s.shift(1).rolling(3).mean()`: both average the 3 rows BEFORE the current one.", True,
        "closed='left' opens the right end of the window.",
        "closed='left' excludes the current row from the window, so it covers rows t-3, t-2 and t-1, which is the same as shifting the series down by one and then using a normal trailing window. "
        "Both are leak-free 'last 3 periods' features. closed='left' reads more clearly and works the same with time windows ('7D'). Whichever you use, apply it inside groupby('entity') so the window doesn't reach into another user's rows.",
        code="import pandas as pd\ns = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])\nprint(s.rolling(3, closed='left').mean().equals(s.shift(1).rolling(3).mean()))",
        topic="windows", level=4),
    mcq("Each user has many rows (one per session). You use plain KFold cross-validation and get far better scores than in production. What's the likely leak, and the fix?",
        ["A user's rows sit in both train and validation; use GroupKFold",
         "A user's rows are not shuffled; use KFold with shuffle=True",
         "A user's rows are split into too many folds; use only 2 folds",
         "A user's rows have unequal classes; use StratifiedKFold"], 0,
        "Does plain KFold know which rows belong to the same user?",
        "Rows from one entity are strongly correlated. With row-level folds the model sees a user's other sessions during training and recognises them in validation, so the score measures memorisation. GroupKFold, given groups=df['user_id'] when splitting, keeps every user in exactly one validation fold, which simulates predicting for new users. If production is 'existing users, future sessions', split by time instead (or do both).",
        diagram="""
KFold (rows):     fold1: u1 u2 u3 | fold2: u1 u2 u3   <- shared
GroupKFold:       fold1: u1 u1 u1 | fold2: u2 u2 u3   <- disjoint""",
        topic="ml-features", level=4),
    mcq("pandas 3.0 changes the default dtype of text columns. With `pd.options.future.infer_string = True` in pandas 2.2 you can preview it. What do you get for `pd.Series(['a', None])`?",
        ["A string dtype, with the missing value as NaN",
         "An object dtype, with the missing value as None",
         "A category dtype, with the missing value as code -1",
         "A bytes dtype, with the missing value as b''"], 0,
        "Think about why pandas would want to change how text is stored.",
        "With the option on (and pyarrow installed), 2.2 infers 'string[pyarrow_numpy]', the preview of pandas 3.0's default str dtype. It holds only strings, uses NaN as the missing marker (so isna and fillna behave as before), and runs many .str methods in compiled Arrow code with much less memory. Code that checks dtype == object, or puts non-strings into a text column, will break on upgrade. Turning the option on in CI is a cheap way to find those spots early.",
        code="import pandas as pd\npd.options.future.infer_string = True\ns = pd.Series(['a', None])\nprint(s.dtype, s.isna().tolist())\npd.options.future.infer_string = False",
        topic="strings", level=4),
    fill("To make `pd.concat` raise instead of silently producing duplicate index labels (e.g. two files that both start at 0), pass `____=True`.",
        "verify_integrity",
        "It verifies the integrity of the new index.",
        "verify_integrity=True checks that the result's index is unique and raises ValueError ('Indexes have overlapping values') otherwise. Duplicate labels are dangerous later: df.loc[0] returns several rows, and assignments align to the wrong rows. "
        "If the old labels don't mean anything, use ignore_index=True instead. If they do (ids), verify_integrity catches the overlap at load time rather than three steps later.",
        topic="concat", level=4),
]
