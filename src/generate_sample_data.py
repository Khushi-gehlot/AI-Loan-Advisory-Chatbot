"""Generate SYNTHETIC loan-policy PDFs for the project.

The brief says no fixed dataset is provided and interns should simulate
financial documents. This script creates a handful of realistic *but entirely
fictional* loan policy PDFs so you have something to build and test on.

Run:
    python -m src.generate_sample_data

Everything here is made up for an educational demo. The lender name
("Sample Finance") is fictional and every figure is invented.
"""

from __future__ import annotations

from fpdf import FPDF

from . import config

DISCLAIMER = (
    "SYNTHETIC DOCUMENT - FICTIONAL DATA FOR AN EDUCATIONAL PROJECT ONLY. "
    "'Sample Finance' is not a real company. All figures are invented."
)

# Each document: (filename, title, list-of-(heading, body) sections)
DOCUMENTS = [
    (
        "home_loan_policy.pdf",
        "Sample Finance - Home Loan Policy",
        [
            (
                "1. Eligibility",
                "Salaried applicants must be aged 21 to 60 years. Self-employed "
                "applicants must be aged 25 to 65 years at loan maturity. The "
                "minimum net monthly income required is Rs. 25,000 for salaried "
                "applicants and a minimum annual income of Rs. 4,00,000 for "
                "self-employed applicants. Applicants must be resident Indian "
                "citizens with a minimum credit score of 700.",
            ),
            (
                "2. Loan Amount and Tenure",
                "The minimum loan amount is Rs. 5,00,000 and the maximum is "
                "Rs. 5,00,00,000. The maximum tenure is 30 years for salaried "
                "applicants and 20 years for self-employed applicants. Sample "
                "Finance funds up to 80 percent of the property value (Loan to "
                "Value ratio) for loans up to Rs. 75,00,000, and up to 75 "
                "percent for higher amounts.",
            ),
            (
                "3. Interest Rate",
                "Home loan interest rates range from 8.50 percent to 10.25 "
                "percent per annum on a floating basis, linked to the Sample "
                "Finance benchmark rate. Fixed-rate options are available for "
                "the first 3 years at 9.75 percent per annum. The exact rate "
                "depends on the applicant's credit score, loan amount and "
                "income profile.",
            ),
            (
                "4. Fees and Charges",
                "Processing fee is 0.50 percent of the loan amount, subject to a "
                "minimum of Rs. 5,000 and a maximum of Rs. 25,000, plus "
                "applicable taxes. There are no prepayment or foreclosure "
                "charges on floating-rate home loans. Late EMI payment attracts "
                "a penalty of 2 percent per month on the overdue amount.",
            ),
            (
                "5. Required Documents",
                "Identity proof (Aadhaar, PAN), address proof, last 3 months "
                "salary slips or 2 years income-tax returns for self-employed, "
                "last 6 months bank statements, and property documents "
                "including the sale agreement and title deed.",
            ),
        ],
    ),
    (
        "personal_loan_policy.pdf",
        "Sample Finance - Personal Loan Policy",
        [
            (
                "1. Eligibility",
                "Available to salaried applicants aged 23 to 58 years with a "
                "minimum net monthly income of Rs. 20,000 and at least 1 year "
                "of total work experience with 6 months at the current "
                "employer. A minimum credit score of 720 is required. Personal "
                "loans are unsecured and require no collateral.",
            ),
            (
                "2. Loan Amount and Tenure",
                "Personal loans range from Rs. 50,000 to Rs. 20,00,000. Tenure "
                "ranges from 12 months to 60 months. The sanctioned amount is "
                "generally capped so that total EMIs (including this loan) do "
                "not exceed 50 percent of the applicant's net monthly income "
                "(FOIR - Fixed Obligation to Income Ratio).",
            ),
            (
                "3. Interest Rate and Charges",
                "Interest rates range from 11.00 percent to 18.00 percent per "
                "annum on a reducing-balance basis. Processing fee is up to 2 "
                "percent of the loan amount plus taxes. Foreclosure is allowed "
                "after 12 EMIs with a charge of 4 percent on the outstanding "
                "principal. Late payment penalty is Rs. 500 plus 2 percent per "
                "month on the overdue EMI.",
            ),
            (
                "4. Required Documents",
                "PAN and Aadhaar, last 3 months salary slips, last 6 months "
                "bank statements showing salary credit, and one passport-size "
                "photograph.",
            ),
        ],
    ),
    (
        "car_loan_policy.pdf",
        "Sample Finance - Car Loan Policy",
        [
            (
                "1. Eligibility and Loan-to-Value",
                "Salaried and self-employed applicants aged 21 to 65 years are "
                "eligible. Minimum net monthly income is Rs. 20,000. Sample "
                "Finance funds up to 90 percent of the on-road price for new "
                "cars and up to 80 percent of the valuation for used cars up to "
                "5 years old. Minimum credit score required is 690.",
            ),
            (
                "2. Loan Amount, Tenure and Rate",
                "Loan amounts range from Rs. 1,00,000 to Rs. 1,00,00,000. "
                "Tenure ranges from 12 to 84 months for new cars and up to 60 "
                "months for used cars. Interest rates range from 9.25 percent "
                "to 13.50 percent per annum on a reducing-balance basis.",
            ),
            (
                "3. Fees",
                "Processing fee is Rs. 3,000 to Rs. 10,000 depending on loan "
                "amount, plus taxes. Foreclosure charge is 3 percent of the "
                "outstanding principal after 6 EMIs. The car is hypothecated to "
                "Sample Finance until the loan is fully repaid.",
            ),
        ],
    ),
    (
        "education_loan_policy.pdf",
        "Sample Finance - Education Loan Policy",
        [
            (
                "1. Eligibility",
                "Available to Indian students aged 18 to 35 years who have "
                "secured admission to a recognised institution in India or "
                "abroad. A co-applicant (parent or guardian) is mandatory. "
                "Admission confirmation and a fee structure from the "
                "institution are required.",
            ),
            (
                "2. Loan Amount and Margin",
                "Loans up to Rs. 10,00,000 are available for study in India and "
                "up to Rs. 50,00,000 for study abroad. For loans above Rs. "
                "4,00,000, the student must fund a margin of 5 percent for "
                "studies in India and 15 percent for studies abroad. No "
                "collateral is required for loans up to Rs. 7,50,000.",
            ),
            (
                "3. Interest and Moratorium",
                "Interest rates range from 9.00 percent to 12.00 percent per "
                "annum. A moratorium (repayment holiday) applies during the "
                "course period plus 12 months after course completion. Interest "
                "accrues during the moratorium; paying simple interest during "
                "this period earns a 1 percent rate concession.",
            ),
        ],
    ),
    (
        "emi_and_general_rules.pdf",
        "Sample Finance - EMI, Interest and General Rules",
        [
            (
                "1. How EMI is Calculated",
                "EMI (Equated Monthly Instalment) is calculated using the "
                "formula EMI = P * r * (1 + r)^n / ((1 + r)^n - 1), where P is "
                "the principal, r is the monthly interest rate (annual rate "
                "divided by 12 and by 100), and n is the number of monthly "
                "instalments. For example, a loan of Rs. 10,00,000 at 10 "
                "percent per annum for 120 months has an EMI of about Rs. "
                "13,215.",
            ),
            (
                "2. Foreclosure and Prepayment",
                "Prepayment means paying extra towards the principal to reduce "
                "tenure or EMI. Foreclosure means closing the loan entirely "
                "before the tenure ends. Floating-rate home loans have no "
                "prepayment charges. Personal and car loans have foreclosure "
                "charges as stated in their respective policies.",
            ),
            (
                "3. Credit Score",
                "A credit score (such as CIBIL) ranges from 300 to 900. A score "
                "of 750 or above is considered excellent and improves approval "
                "odds and interest rates. Scores below 650 may lead to "
                "rejection or higher rates.",
            ),
            (
                "4. FOIR",
                "FOIR (Fixed Obligation to Income Ratio) is the share of net "
                "monthly income already committed to EMIs and fixed "
                "obligations. Sample Finance generally requires FOIR after the "
                "new loan to stay at or below 50 percent for salaried "
                "applicants.",
            ),
            (
                "5. Grievance and Turnaround",
                "Loan applications are typically decided within 7 working days "
                "of receiving complete documents. Complaints can be raised at "
                "the nearest branch and are acknowledged within 48 hours.",
            ),
        ],
    ),
]


class _PolicyPDF(FPDF):
    """A small PDF layout with a title, footer disclaimer and page numbers."""

    def footer(self) -> None:
        self.set_y(-15)
        self.set_font("Helvetica", "I", 7)
        self.set_text_color(120, 120, 120)
        self.multi_cell(0, 4, DISCLAIMER, align="C")
        self.set_y(-8)
        self.cell(0, 4, f"Page {self.page_no()}", align="C")


def _build_pdf(title: str, sections: list[tuple[str, str]]) -> _PolicyPDF:
    pdf = _PolicyPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 15)
    pdf.set_text_color(20, 20, 20)
    pdf.multi_cell(0, 9, title)
    pdf.ln(3)

    for heading, body in sections:
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(30, 60, 120)
        pdf.multi_cell(0, 6, heading)
        pdf.ln(1)

        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(40, 40, 40)
        pdf.multi_cell(0, 5.5, body)
        pdf.ln(3)

    return pdf


def main() -> None:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    for filename, title, sections in DOCUMENTS:
        pdf = _build_pdf(title, sections)
        out_path = config.DATA_DIR / filename
        pdf.output(str(out_path))
        print(f"  wrote {out_path}")
    print(f"\nDone. {len(DOCUMENTS)} synthetic loan PDFs are in {config.DATA_DIR}")


if __name__ == "__main__":
    main()
