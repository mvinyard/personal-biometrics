# -- import packages: ---------------------------------------------------------
import json
import numpy
import pandas
import scipy.stats

# -- set type hints: ----------------------------------------------------------
from typing import Any, Dict, List, Tuple


def load_data(filepath: str = "data.csv") -> pandas.DataFrame:
    """Load and preprocess the data."""
    df = pandas.read_csv(filepath)
    df["datetime"] = pandas.to_datetime(df["datetime"])
    df = df.sort_values("datetime").reset_index(drop=True)
    return df


def daily_frequency_stats(df: pandas.DataFrame) -> Dict:
    """Compute daily frequency statistics."""
    # Create date column (without time)
    df["date"] = df["datetime"].dt.date
    
    # Count events per day
    daily_counts = df.groupby("date").size()
    
    # Create full date range
    date_range = pandas.date_range(
        start=df["datetime"].min().date(),
        end=df["datetime"].max().date(),
        freq="D"
    )
    
    # Fill missing days with 0
    daily_counts_full = daily_counts.reindex(date_range.date, fill_value=0)
    
    stats = {
        "mean": float(daily_counts.mean()),
        "variance": float(daily_counts.var()),
        "std_dev": float(daily_counts.std()),
        "median": float(daily_counts.median()),
        "min": int(daily_counts.min()),
        "max": int(daily_counts.max()),
        "days_with_zero": int((daily_counts_full == 0).sum()),
        "days_with_one": int((daily_counts_full == 1).sum()),
        "days_with_two_or_more": int((daily_counts_full >= 2).sum()),
        "total_days": len(date_range),
        "total_events": len(df),
        "daily_counts": daily_counts_full,
    }
    
    return stats


def weekly_trends(df: pandas.DataFrame) -> Dict:
    """Compute weekly trends."""
    df["week"] = df["datetime"].dt.to_period("W")
    weekly_counts = df.groupby("week").size()
    
    return {
        "mean_per_week": float(weekly_counts.mean()),
        "std_per_week": float(weekly_counts.std()),
        "weekly_counts": weekly_counts,
    }


def monthly_trends(df: pandas.DataFrame) -> Dict:
    """Compute monthly trends."""
    df["month"] = df["datetime"].dt.to_period("M")
    monthly_counts = df.groupby("month").size()
    
    return {
        "mean_per_month": float(monthly_counts.mean()),
        "std_per_month": float(monthly_counts.std()),
        "monthly_counts": monthly_counts,
    }


def inter_event_intervals(df: pandas.DataFrame) -> Dict:
    """Compute inter-event interval statistics."""
    # Calculate time differences between consecutive events
    intervals_hours = df["datetime"].diff().dt.total_seconds() / 3600
    intervals_hours = intervals_hours.dropna()
    
    # Convert to days for readability
    intervals_days = intervals_hours / 24
    
    mean_hours = float(intervals_hours.mean())
    std_hours = float(intervals_hours.std())
    cv = std_hours / mean_hours if mean_hours > 0 else 0.0
    regularity_score = 1.0 / cv if cv > 0 else float("inf")
    
    return {
        "mean_hours": mean_hours,
        "mean_days": float(intervals_days.mean()),
        "median_hours": float(intervals_hours.median()),
        "median_days": float(intervals_days.median()),
        "std_hours": std_hours,
        "std_days": float(intervals_days.std()),
        "min_hours": float(intervals_hours.min()),
        "min_days": float(intervals_days.min()),
        "max_hours": float(intervals_hours.max()),
        "max_days": float(intervals_days.max()),
        "coefficient_of_variation": cv,
        "regularity_score": regularity_score,
        "intervals_hours": intervals_hours.values,
        "intervals_days": intervals_days.values,
    }


def circular_mean_time_of_day(df: pandas.DataFrame) -> Dict:
    """Compute circular statistics for time of day."""
    # Extract hour and minute as decimal hours
    hours_decimal = df["datetime"].dt.hour + df["datetime"].dt.minute / 60.0
    
    # Convert to radians (24-hour cycle)
    angles_rad = (hours_decimal / 24.0) * 2 * numpy.pi
    
    # Compute circular mean
    sin_mean = numpy.sin(angles_rad).mean()
    cos_mean = numpy.cos(angles_rad).mean()
    
    circular_mean_rad = numpy.arctan2(sin_mean, cos_mean)
    # Convert back to hours (0-24)
    circular_mean_hours = (circular_mean_rad / (2 * numpy.pi)) * 24
    if circular_mean_hours < 0:
        circular_mean_hours += 24
    
    # Circular standard deviation
    R = numpy.sqrt(sin_mean**2 + cos_mean**2)  # Resultant length
    circular_std_rad = numpy.sqrt(-2 * numpy.log(R))
    circular_std_hours = (circular_std_rad / (2 * numpy.pi)) * 24
    
    # Format as time string
    mean_hour = int(circular_mean_hours)
    mean_minute = int((circular_mean_hours - mean_hour) * 60)
    mean_time_str = f"{mean_hour:02d}:{mean_minute:02d}"
    
    return {
        "circular_mean_hours": circular_mean_hours,
        "circular_mean_time": mean_time_str,
        "circular_std_hours": circular_std_hours,
        "resultant_length_R": float(R),
        "angles_rad": angles_rad.values,
        "hours_decimal": hours_decimal.values,
    }


def peak_period_estimation(df: pandas.DataFrame, percentile: float = 0.8) -> Dict:
    """Estimate peak period where specified percentile of events occur."""
    hours_decimal = df["datetime"].dt.hour + df["datetime"].dt.minute / 60.0
    
    # Sort hours
    sorted_hours = numpy.sort(hours_decimal.values)
    
    # Find window that contains percentile of events
    n_events = len(sorted_hours)
    n_in_window = int(n_events * percentile)
    
    # Slide window to find minimum span
    min_span = float("inf")
    best_start = None
    best_end = None
    
    for i in range(n_events - n_in_window + 1):
        window_start = sorted_hours[i]
        window_end = sorted_hours[i + n_in_window - 1]
        
        # Handle wrap-around (e.g., 23:00 to 01:00)
        if window_end < window_start:
            span = (24 - window_start) + window_end
        else:
            span = window_end - window_start
        
        if span < min_span:
            min_span = span
            best_start = window_start
            best_end = window_end
    
    # Format times
    start_hour = int(best_start)
    start_min = int((best_start - start_hour) * 60)
    end_hour = int(best_end)
    end_min = int((best_end - end_hour) * 60)
    
    start_str = f"{start_hour:02d}:{start_min:02d}"
    end_str = f"{end_hour:02d}:{end_min:02d}"
    
    return {
        "percentile": percentile,
        "window_start_hours": best_start,
        "window_end_hours": best_end,
        "window_span_hours": min_span,
        "window_start_time": start_str,
        "window_end_time": end_str,
        "n_events_in_window": n_in_window,
        "total_events": n_events,
    }


def day_of_week_patterns(df: pandas.DataFrame) -> Dict:
    """Analyze day of week patterns."""
    df["day_of_week"] = df["datetime"].dt.day_name()
    df["day_of_week_num"] = df["datetime"].dt.dayofweek
    
    day_counts = df.groupby("day_of_week").size()
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    day_counts = day_counts.reindex(day_order, fill_value=0)
    
    # Calculate number of occurrences of each weekday in the date range
    date_range = pandas.date_range(
        start=df["datetime"].min().date(),
        end=df["datetime"].max().date(),
        freq="D"
    )
    weekday_counts_in_range = pandas.Series([d.strftime("%A") for d in date_range.date]).value_counts()
    weekday_counts_in_range = weekday_counts_in_range.reindex(day_order, fill_value=0)
    
    # Mean events per occurrence of each weekday
    mean_per_occurrence = day_counts / weekday_counts_in_range
    mean_per_occurrence = mean_per_occurrence.fillna(0)
    
    return {
        "total_counts_by_day": day_counts.to_dict(),
        "mean_per_occurrence": mean_per_occurrence.to_dict(),
        "mean_per_day": float(day_counts.mean()),
        "std_per_day": float(day_counts.std()),
    }


def rolling_averages(df: pandas.DataFrame) -> Dict:
    """Compute rolling averages."""
    # Create daily counts time series
    df["date"] = df["datetime"].dt.date
    daily_counts = df.groupby("date").size()
    date_range = pandas.date_range(
        start=df["datetime"].min().date(),
        end=df["datetime"].max().date(),
        freq="D"
    )
    daily_counts_full = daily_counts.reindex(date_range.date, fill_value=0)
    
    # Compute rolling averages
    rolling_7d = daily_counts_full.rolling(window=7, center=True).mean()
    rolling_14d = daily_counts_full.rolling(window=14, center=True).mean()
    rolling_30d = daily_counts_full.rolling(window=30, center=True).mean()
    
    return {
        "rolling_7d_mean": float(rolling_7d.mean()),
        "rolling_14d_mean": float(rolling_14d.mean()),
        "rolling_30d_mean": float(rolling_30d.mean()),
        "rolling_7d": rolling_7d,
        "rolling_14d": rolling_14d,
        "rolling_30d": rolling_30d,
        "dates": date_range.date,
    }


def trend_regression(df: pandas.DataFrame) -> Dict:
    """Compute linear regression trend over time."""
    # Create numeric time variable (days since start)
    start_date = df["datetime"].min()
    df["days_since_start"] = (df["datetime"] - start_date).dt.total_seconds() / (24 * 3600)
    
    # Create daily counts
    df["date"] = df["datetime"].dt.date
    daily_counts = df.groupby("date").size()
    date_range = pandas.date_range(
        start=df["datetime"].min().date(),
        end=df["datetime"].max().date(),
        freq="D"
    )
    daily_counts_full = daily_counts.reindex(date_range.date, fill_value=0)
    
    # Create time series for regression
    days_since_start = numpy.array([(d - start_date.date()).days for d in date_range.date])
    
    # Linear regression
    slope, intercept, r_value, p_value, std_err = scipy.stats.linregress(
        days_since_start, daily_counts_full.values
    )
    
    return {
        "slope_per_day": float(slope),
        "slope_per_week": float(slope * 7),
        "slope_per_month": float(slope * 30),
        "intercept": float(intercept),
        "r_squared": float(r_value**2),
        "p_value": float(p_value),
        "std_err": float(std_err),
        "trend_direction": "increasing" if slope > 0 else "decreasing" if slope < 0 else "stable",
    }


def print_report(results: Dict):
    """Print comprehensive report."""
    print("=" * 80)
    print("COMPREHENSIVE BIOMETRIC ANALYSIS REPORT")
    print("=" * 80)
    print()
    
    # Daily Frequency Statistics
    print("1. DAILY FREQUENCY STATISTICS")
    print("-" * 80)
    daily = results["daily_frequency"]
    print(f"  Mean events per day:        {daily['mean']:.3f}")
    print(f"  Median events per day:     {daily['median']:.3f}")
    print(f"  Standard deviation:        {daily['std_dev']:.3f}")
    print(f"  Variance:                  {daily['variance']:.3f}")
    print(f"  Min events per day:        {daily['min']}")
    print(f"  Max events per day:        {daily['max']}")
    print(f"  Total days in period:      {daily['total_days']}")
    print(f"  Total events:              {daily['total_events']}")
    print(f"  Days with 0 events:        {daily['days_with_zero']} ({daily['days_with_zero']/daily['total_days']*100:.1f}%)")
    print(f"  Days with 1 event:         {daily['days_with_one']} ({daily['days_with_one']/daily['total_days']*100:.1f}%)")
    print(f"  Days with ≥2 events:       {daily['days_with_two_or_more']} ({daily['days_with_two_or_more']/daily['total_days']*100:.1f}%)")
    print()
    
    # Weekly Trends
    print("2. WEEKLY TRENDS")
    print("-" * 80)
    weekly = results["weekly_trends"]
    print(f"  Mean events per week:      {weekly['mean_per_week']:.2f}")
    print(f"  Std dev per week:          {weekly['std_per_week']:.2f}")
    print()
    
    # Monthly Trends
    print("3. MONTHLY TRENDS")
    print("-" * 80)
    monthly = results["monthly_trends"]
    print(f"  Mean events per month:     {monthly['mean_per_month']:.2f}")
    print(f"  Std dev per month:         {monthly['std_per_month']:.2f}")
    print()
    
    # Inter-Event Intervals
    print("4. INTER-EVENT INTERVAL STATISTICS")
    print("-" * 80)
    intervals = results["inter_event_intervals"]
    print(f"  Mean interval:             {intervals['mean_hours']:.2f} hours ({intervals['mean_days']:.2f} days)")
    print(f"  Median interval:           {intervals['median_hours']:.2f} hours ({intervals['median_days']:.2f} days)")
    print(f"  Standard deviation:        {intervals['std_hours']:.2f} hours ({intervals['std_days']:.2f} days)")
    print(f"  Minimum interval:          {intervals['min_hours']:.2f} hours ({intervals['min_days']:.2f} days)")
    print(f"  Maximum interval:          {intervals['max_hours']:.2f} hours ({intervals['max_days']:.2f} days)")
    print(f"  Coefficient of variation:  {intervals['coefficient_of_variation']:.3f}")
    print(f"  Regularity score (1/CV):   {intervals['regularity_score']:.3f}")
    print()
    
    # Time of Day Analysis
    print("5. TIME OF DAY ANALYSIS")
    print("-" * 80)
    time_of_day = results["time_of_day"]
    print(f"  Circular mean time:        {time_of_day['circular_mean_time']}")
    print(f"  Circular mean (hours):     {time_of_day['circular_mean_hours']:.2f}")
    print(f"  Circular std dev (hours):  {time_of_day['circular_std_hours']:.2f}")
    print(f"  Resultant length (R):      {time_of_day['resultant_length_R']:.3f}")
    print()
    
    # Peak Period
    print("6. PEAK PERIOD ESTIMATION")
    print("-" * 80)
    peak = results["peak_period"]
    print(f"  {peak['percentile']*100:.0f}% of events occur between:  {peak['window_start_time']} - {peak['window_end_time']}")
    print(f"  Window span:               {peak['window_span_hours']:.2f} hours")
    print(f"  Events in window:          {peak['n_events_in_window']} / {peak['total_events']}")
    print()
    
    # Day of Week Patterns
    print("7. DAY OF WEEK PATTERNS")
    print("-" * 80)
    dow = results["day_of_week"]
    print(f"  Mean events per day:       {dow['mean_per_day']:.2f}")
    print(f"  Std dev per day:           {dow['std_per_day']:.2f}")
    print("  Total events by day of week:")
    for day, count in dow["total_counts_by_day"].items():
        mean_per_occ = dow["mean_per_occurrence"][day]
        print(f"    {day:12s}: {count:3d} total (mean: {mean_per_occ:.3f} per occurrence)")
    print()
    
    # Rolling Averages
    print("8. ROLLING AVERAGES")
    print("-" * 80)
    rolling = results["rolling_averages"]
    print(f"  7-day rolling mean:        {rolling['rolling_7d_mean']:.3f}")
    print(f"  14-day rolling mean:       {rolling['rolling_14d_mean']:.3f}")
    print(f"  30-day rolling mean:       {rolling['rolling_30d_mean']:.3f}")
    print()
    
    # Trend Regression
    print("9. TREND DETECTION (LINEAR REGRESSION)")
    print("-" * 80)
    trend = results["trend_regression"]
    print(f"  Slope (per day):           {trend['slope_per_day']:.6f}")
    print(f"  Slope (per week):          {trend['slope_per_week']:.4f}")
    print(f"  Slope (per month):        {trend['slope_per_month']:.4f}")
    print(f"  R-squared:                 {trend['r_squared']:.4f}")
    print(f"  P-value:                   {trend['p_value']:.4e}")
    print(f"  Trend direction:           {trend['trend_direction']}")
    print()
    
    print("=" * 80)


def prepare_json_data(results: Dict, df: pandas.DataFrame) -> Dict:
    """Prepare results for JSON export, converting pandas/numpy types."""
    json_results = {}
    
    # Daily frequency
    daily = results["daily_frequency"]
    daily_counts = daily["daily_counts"]
    json_results["daily_frequency"] = {
        "mean": daily["mean"],
        "median": daily["median"],
        "std_dev": daily["std_dev"],
        "variance": daily["variance"],
        "min": daily["min"],
        "max": daily["max"],
        "total_days": daily["total_days"],
        "total_events": daily["total_events"],
        "days_with_zero": daily["days_with_zero"],
        "days_with_one": daily["days_with_one"],
        "days_with_two_or_more": daily["days_with_two_or_more"],
        "daily_counts_data": {
            "dates": [str(d) for d in daily_counts.index],
            "counts": [int(c) for c in daily_counts.values],
        }
    }
    
    # Weekly trends
    weekly = results["weekly_trends"]
    json_results["weekly_trends"] = {
        "mean_per_week": weekly["mean_per_week"],
        "std_per_week": weekly["std_per_week"],
        "weekly_data": {
            "weeks": [str(w) for w in weekly["weekly_counts"].index],
            "counts": [int(c) for c in weekly["weekly_counts"].values],
        }
    }
    
    # Monthly trends
    monthly = results["monthly_trends"]
    json_results["monthly_trends"] = {
        "mean_per_month": monthly["mean_per_month"],
        "std_per_month": monthly["std_per_month"],
        "monthly_data": {
            "months": [str(m) for m in monthly["monthly_counts"].index],
            "counts": [int(c) for c in monthly["monthly_counts"].values],
        }
    }
    
    # Inter-event intervals
    intervals = results["inter_event_intervals"]
    json_results["inter_event_intervals"] = {
        "mean_hours": intervals["mean_hours"],
        "mean_days": intervals["mean_days"],
        "median_hours": intervals["median_hours"],
        "median_days": intervals["median_days"],
        "std_hours": intervals["std_hours"],
        "std_days": intervals["std_days"],
        "min_hours": intervals["min_hours"],
        "min_days": intervals["min_days"],
        "max_hours": intervals["max_hours"],
        "max_days": intervals["max_days"],
        "coefficient_of_variation": intervals["coefficient_of_variation"],
        "regularity_score": intervals["regularity_score"],
        "intervals_hours": [float(h) for h in intervals["intervals_hours"]],
    }
    
    # Time of day
    time_of_day = results["time_of_day"]
    json_results["time_of_day"] = {
        "circular_mean_hours": time_of_day["circular_mean_hours"],
        "circular_mean_time": time_of_day["circular_mean_time"],
        "circular_std_hours": time_of_day["circular_std_hours"],
        "resultant_length_R": time_of_day["resultant_length_R"],
        "hours_data": [float(h) for h in time_of_day["hours_decimal"]],
    }
    
    # Peak period
    json_results["peak_period"] = results["peak_period"]
    
    # Day of week
    dow = results["day_of_week"]
    json_results["day_of_week"] = {
        "total_counts_by_day": dow["total_counts_by_day"],
        "mean_per_occurrence": {k: float(v) for k, v in dow["mean_per_occurrence"].items()},
        "mean_per_day": dow["mean_per_day"],
        "std_per_day": dow["std_per_day"],
    }
    
    # Rolling averages
    rolling = results["rolling_averages"]
    json_results["rolling_averages"] = {
        "rolling_7d_mean": rolling["rolling_7d_mean"],
        "rolling_14d_mean": rolling["rolling_14d_mean"],
        "rolling_30d_mean": rolling["rolling_30d_mean"],
        "rolling_data": {
            "dates": [str(d) for d in rolling["dates"]],
            "rolling_7d": [float(v) if not pandas.isna(v) else None for v in rolling["rolling_7d"].values],
            "rolling_14d": [float(v) if not pandas.isna(v) else None for v in rolling["rolling_14d"].values],
            "rolling_30d": [float(v) if not pandas.isna(v) else None for v in rolling["rolling_30d"].values],
        }
    }
    
    # Trend regression
    json_results["trend_regression"] = results["trend_regression"]
    
    # Add metadata
    json_results["metadata"] = {
        "start_date": str(df["datetime"].min()),
        "end_date": str(df["datetime"].max()),
        "total_events": len(df),
    }
    
    return json_results


def main():
    """Main analysis function."""
    # Load data
    df = load_data("data.csv")
    
    print(f"Loaded {len(df)} events from {df['datetime'].min()} to {df['datetime'].max()}")
    print()
    
    # Compute all statistics
    results = {
        "daily_frequency": daily_frequency_stats(df),
        "weekly_trends": weekly_trends(df),
        "monthly_trends": monthly_trends(df),
        "inter_event_intervals": inter_event_intervals(df),
        "time_of_day": circular_mean_time_of_day(df),
        "peak_period": peak_period_estimation(df, percentile=0.8),
        "day_of_week": day_of_week_patterns(df),
        "rolling_averages": rolling_averages(df),
        "trend_regression": trend_regression(df),
    }
    
    # Print report
    print_report(results)
    
    # Export JSON for dashboard
    json_data = prepare_json_data(results, df)
    with open("data.json", "w") as f:
        json.dump(json_data, f, indent=2)
    print("\nExported data to data.json for dashboard")
    
    return results


if __name__ == "__main__":
    main()

