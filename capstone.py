"""
Gradebook - GPA & CGPA calculator (command line)
Run:  python gpa_calculator.py
"""

SCALES = {
    "4": {
        "max": 4.0,
        "grades": {
            "A+": 4.0, "A": 4.0, "A-": 3.7,
            "B+": 3.3, "B": 3.0, "B-": 2.7,
            "C+": 2.3, "C": 2.0, "C-": 1.7,
            "D+": 1.3, "D": 1.0, "F": 0.0,
        },
    },
    "10": {
        "max": 10.0,
        "grades": {"O": 10, "A+": 9, "A": 8, "B+": 7, "B": 6, "C": 5, "P": 4, "F": 0},
    },
}


# ---------- core calculations ----------

def semester_gpa(courses, grade_points):
    """courses = [(name, credits, grade), ...] -> (gpa, total_credits, total_points)"""
    total_credits = sum(c for _, c, _ in courses if c > 0)
    total_points = sum(c * grade_points[g] for _, c, g in courses if c > 0)
    gpa = total_points / total_credits if total_credits else 0.0
    return gpa, total_credits, total_points


def cumulative_gpa(prev_cgpa, prev_credits, sem_gpa, sem_credits):
    """Weighted average of the previous record and this semester."""
    total = prev_credits + sem_credits
    return (prev_cgpa * prev_credits + sem_gpa * sem_credits) / total if total else 0.0


def needed_gpa(current_cgpa, credits_done, credits_left, target):
    """GPA required across the remaining credits to reach the target CGPA."""
    return (target * (credits_done + credits_left) - current_cgpa * credits_done) / credits_left


def standing(gpa, max_gpa):
    frac = gpa / max_gpa
    if frac >= 0.90: return "Outstanding work"
    if frac >= 0.75: return "Strong standing"
    if frac >= 0.60: return "Good standing"
    if frac >= 0.40: return "Needs attention"
    return "At risk, talk to an advisor"


def letter_from_gpa(gpa):
    return "A" if gpa >= 3.5 else "B" if gpa >= 2.5 else "C" if gpa >= 1.5 else "D" if gpa >= 0.5 else "F"


# ---------- input helpers ----------

def ask_float(prompt, minimum=0.0, blank_ok=False):
    while True:
        raw = input(prompt).strip()
        if raw == "" and blank_ok:
            return None
        try:
            value = float(raw)
            if value < minimum:
                print(f"  Enter a number of {minimum:g} or more.")
                continue
            return value
        except ValueError:
            print("  Enter a valid number.")


def ask_grade(grade_points):
    options = ", ".join(grade_points)
    while True:
        g = input(f"  Grade ({options}): ").strip().upper()
        if g in grade_points:
            return g
        print("  That grade is not on this scale.")


# ---------- main program ----------

def main():
    print("=" * 46)
    print("   GRADEBOOK  -  GPA & CGPA CALCULATOR")
    print("=" * 46)

    choice = ""
    while choice not in SCALES:
        choice = input("Grading scale - type 4 for 4.0 or 10 for 10-point: ").strip()
    scale = SCALES[choice]
    grade_points, max_gpa = scale["grades"], scale["max"]

    # collect courses
    courses = []
    print("\nAdd your courses. Leave the name blank to finish.\n")
    while True:
        name = input(f"Course {len(courses) + 1} name: ").strip()
        if not name:
            if courses:
                break
            print("  Add at least one course.")
            continue
        credits = ask_float("  Credits: ", minimum=0.0)
        grade = ask_grade(grade_points)
        courses.append((name, credits, grade))

    gpa, total_credits, total_points = semester_gpa(courses, grade_points)

    # results table
    print("\n" + "-" * 46)
    print(f"{'Course':<22}{'Credits':>8}{'Grade':>7}{'Points':>9}")
    print("-" * 46)
    for name, credits, grade in courses:
        print(f"{name[:21]:<22}{credits:>8g}{grade:>7}{credits * grade_points[grade]:>9.1f}")
    print("-" * 46)

    print(f"Total credits : {total_credits:g}")
    print(f"Total points  : {total_points:.1f}")
    print(f"Semester GPA  : {gpa:.2f} / {max_gpa:.1f}")
    if choice == "10":
        print(f"Approx. %     : {gpa * 9.5:.1f}%")
    else:
        print(f"Letter        : {letter_from_gpa(gpa)}")
    print(f"Standing      : {standing(gpa, max_gpa)}")

    # grade distribution
    print("\nCredits by grade:")
    by_grade = {}
    for _, credits, grade in courses:
        by_grade[grade] = by_grade.get(grade, 0) + credits
    for grade, credits in by_grade.items():
        bar = "#" * int(round(credits / total_credits * 30)) if total_credits else ""
        print(f"  {grade:<3} {bar} {credits:g} cr")

    # cumulative GPA
    print("\n--- Cumulative GPA (press Enter to skip) ---")
    prev_cgpa = ask_float("Previous CGPA: ", blank_ok=True)
    if prev_cgpa is None:
        return
    prev_credits = ask_float("Credits completed before this semester: ")
    new_cgpa = cumulative_gpa(prev_cgpa, prev_credits, gpa, total_credits)
    change = new_cgpa - prev_cgpa
    print(f"New cumulative GPA: {new_cgpa:.2f} "
          f"({'up' if change >= 0 else 'down'} {abs(change):.2f}) "
          f"across {prev_credits + total_credits:g} credits")

    # target planner
    print("\n--- Target planner (press Enter to skip) ---")
    remaining = ask_float("Credits remaining after this semester: ", blank_ok=True)
    if remaining is None or remaining == 0:
        return
    target = ask_float("Target final CGPA: ")
    need = needed_gpa(new_cgpa, prev_credits + total_credits, remaining, target)
    if need > max_gpa:
        print(f"Not reachable: you would need {need:.2f}, above the {max_gpa:.1f} maximum.")
    elif need <= 0:
        print("You have already secured this target.")
    else:
        print(f"You need an average GPA of {need:.2f} across the next {remaining:g} credits.")


if __name__ == "__main__":
    main()