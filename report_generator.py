import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.backends.backend_pdf as pdf_backend
from openpyxl import load_workbook
from openpyxl.drawing.image import Image as XLImage
from data_cleaner import load_data, clean_data
import os

CHART_DIR = "charts"
os.makedirs(CHART_DIR, exist_ok=True)

def save_chart(fig, filename):
    path = os.path.join(CHART_DIR, filename)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path

def generate_charts(df):
    chart_paths = []

    # 1. Salary by Department (Bar)
    fig, ax = plt.subplots()
    df.groupby("Department")["Salary"].mean().sort_values().plot(kind="barh", ax=ax, color="steelblue")
    ax.set_title("Average Salary by Department")
    ax.set_xlabel("Avg Salary ($)")
    chart_paths.append(save_chart(fig, "salary_by_dept.png"))

    # 2. Performance Distribution (Pie)
    fig, ax = plt.subplots()
    df["Performance"].value_counts().plot(kind="pie", ax=ax, autopct="%1.1f%%", startangle=90)
    ax.set_ylabel("")
    ax.set_title("Performance Distribution")
    chart_paths.append(save_chart(fig, "performance_dist.png"))

    # 3. Age Distribution (Histogram)
    fig, ax = plt.subplots()
    df["Age"].plot(kind="hist", bins=8, ax=ax, color="coral", edgecolor="black")
    ax.set_title("Age Distribution")
    ax.set_xlabel("Age")
    chart_paths.append(save_chart(fig, "age_dist.png"))

    # 4. Headcount by Department (Bar)
    fig, ax = plt.subplots()
    df["Department"].value_counts().plot(kind="bar", ax=ax, color="mediumseagreen", edgecolor="black")
    ax.set_title("Headcount by Department")
    ax.set_xlabel("Department")
    ax.set_ylabel("Count")
    plt.xticks(rotation=30)
    chart_paths.append(save_chart(fig, "headcount_by_dept.png"))

    return chart_paths

def generate_summary(df):
    return pd.DataFrame({
        "Metric": [
            "Total Employees",
            "Average Age",
            "Average Salary ($)",
            "Highest Salary ($)",
            "Lowest Salary ($)",
            "Departments",
            "Top Performer %",
        ],
        "Value": [
            len(df),
            round(df["Age"].mean(), 1),
            round(df["Salary"].mean(), 0),
            df["Salary"].max(),
            df["Salary"].min(),
            df["Department"].nunique(),
            round((df["Performance"] == "Excellent").mean() * 100, 1),
        ]
    })

def export_excel_report(df, summary, chart_paths, output="report.xlsx"):
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Cleaned Data", index=False)
        summary.to_excel(writer, sheet_name="Summary", index=False)

        dept_stats = df.groupby("Department").agg(
            Headcount=("Name", "count"),
            Avg_Age=("Age", "mean"),
            Avg_Salary=("Salary", "mean")
        ).round(1).reset_index()
        dept_stats.to_excel(writer, sheet_name="Dept Stats", index=False)

        perf_stats = df.groupby("Performance").agg(
            Count=("Name", "count"),
            Avg_Salary=("Salary", "mean")
        ).round(0).reset_index()
        perf_stats.to_excel(writer, sheet_name="Performance Stats", index=False)

    # Embed charts into a new Charts sheet
    wb = load_workbook(output)
    ws = wb.create_sheet("Charts")
    positions = ["B2", "M2", "B30", "M30"]
    for path, pos in zip(chart_paths, positions):
        img = XLImage(path)
        img.width, img.height = 400, 280
        ws.add_image(img, pos)
    wb.save(output)
    print(f"Excel report saved: {output}")

def export_pdf_report(df, summary, chart_paths, output="report.pdf"):
    with pdf_backend.PdfPages(output) as pdf:
        # Page 1: Summary table
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.axis("off")
        table = ax.table(
            cellText=summary.values,
            colLabels=summary.columns,
            cellLoc="center", loc="center"
        )
        table.auto_set_font_size(False)
        table.set_fontsize(11)
        table.scale(1.2, 1.8)
        ax.set_title("Employee Data — Summary Report", fontsize=14, pad=20)
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

        # Pages 2+: Charts
        for path in chart_paths:
            fig, ax = plt.subplots(figsize=(8, 5))
            img = plt.imread(path)
            ax.imshow(img)
            ax.axis("off")
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)

    print(f"PDF report saved: {output}")

if __name__ == "__main__":
    df_raw = load_data("sample_data.csv")
    df_clean, cleaning_report = clean_data(df_raw)

    print("\n--- Generating Charts ---")
    chart_paths = generate_charts(df_clean)

    summary = generate_summary(df_clean)
    print("\n--- Summary ---")
    print(summary.to_string(index=False))

    export_excel_report(df_clean, summary, chart_paths)
    export_pdf_report(df_clean, summary, chart_paths)

    print("\nAll reports generated successfully!")
