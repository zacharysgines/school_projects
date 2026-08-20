import pandas as pd
from pybaseball import statcast


COUNT_WOBA = {
    "3-0": 0.622,
    "3-1": 0.470,
    "2-0": 0.436,
    "3-2": 0.384,
    "1-0": 0.355,
    "2-1": 0.352,
    "0-0": 0.310,
    "1-1": 0.293,
    "2-2": 0.273,
    "0-1": 0.262,
    "1-2": 0.223,
    "0-2": 0.196,
}

RUN_VALUES = {
    "ball": {
        "0-2": 0.049583333,
        "1-2": 0.030416667,
        "0-1": 0.056666667,
        "2-2": 0.1625,
        "1-1": 0.013333333,
        "0-0": 0.0525,
        "1-0": 0.049166667,
        "2-1": 0.17,
        "3-2": 0.354583333,
        "2-0": 0.194166667,
        "3-1": 0.252083333,
        "3-0": 0.11875,
    },
    "strike": {
        "0-2": -0.29875,
        "1-2": -0.347916667,
        "0-1": -0.108333333,
        "2-2": -0.377916667,
        "1-1": -0.114583333,
        "0-0": -0.07625,
        "1-0": -0.072916667,
        "2-1": -0.097083333,
        "3-2": -0.540833333,
        "2-0": -0.109166667,
        "3-1": -0.10375,
        "3-0": -0.132916667,
    },
}

START_DATE = "2025-03-27"
END_DATE = "2025-09-27"
OUTPUT_FILE = "statcast_ap25_with_run_value.csv"


def classify_pitch(row):
    pitch_type = row["type"]

    if pitch_type == "X":
        return "contact"
    if pitch_type == "B":
        return "ball"
    if pitch_type == "S":
        return "strike"
    return None


def get_pitch_run_value(row):
    result = row["pitch_result"]
    count = row["count"]

    if result in RUN_VALUES:
        return RUN_VALUES[result].get(count)

    if result == "contact":
        if pd.notna(row["estimated_woba_using_speedangle"]) and pd.notna(row["count_woba"]):
            return (row["estimated_woba_using_speedangle"] - row["count_woba"]) / 1.26

    return None


def add_run_value_columns(data):
    data = data.copy()
    data["estimated_woba_using_speedangle"] = pd.to_numeric(
        data["estimated_woba_using_speedangle"], errors="coerce"
    )
    data["count"] = data["balls"].astype(int).astype(str) + "-" + data["strikes"].astype(int).astype(str)
    data["count_woba"] = data["count"].map(COUNT_WOBA)
    data["pitch_result"] = data.apply(classify_pitch, axis=1)
    data["run_value_change"] = data.apply(get_pitch_run_value, axis=1)
    return data


def main():
    data = statcast(start_dt=START_DATE, end_dt=END_DATE)

    columns_to_save = [
        "pitch_type",
        "game_date",
        "release_speed",
        "player_name",
        "pitcher",
        "events",
        "game_type",
        "balls",
        "strikes",
        "stand",
        "p_throws",
        "type",
        "plate_x",
        "plate_z",
        "release_spin_rate",
        "estimated_ba_using_speedangle",
        "estimated_woba_using_speedangle",
        "pitch_name",
        "estimated_slg_using_speedangle",
        "n_priorpa_thisgame_player_at_bat",
        "api_break_z_with_gravity",
        "api_break_x_arm",
        "api_break_x_batter_in",
    ]

    available_columns = [column for column in columns_to_save if column in data.columns]
    data = data[available_columns]
    data = add_run_value_columns(data)
    data.to_csv(OUTPUT_FILE, index=False)
    print(f"Data saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
