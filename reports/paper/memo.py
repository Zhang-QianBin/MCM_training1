"""Two-page policy memorandum for the English edition."""
pages = [
    [
        ("note", "<b>To</b>&nbsp;&nbsp;University Research Policy Office and Research Funding Committee<br/>"
                 "<b>From</b>&nbsp;&nbsp;{team}<br/>"
                 "<b>Date</b>&nbsp;&nbsp;December 28, 2026<br/>"
                 "<b>Subject</b>&nbsp;&nbsp;A one-year pilot for funding AI research and shared computing"),
        ("note", "Dear Sir/Madam,"),
        ("p", "We ask you to approve a 12-month pilot that gives researchers access to shared computing "
              "and gives the university a firmer basis for its next equipment purchase. Our analysis of "
              "1,102 notable AI models [R1] shows why the university needs its own usage records. Training compute per model has risen, but even forecasts with similar historical errors imply very "
              "different capacity needs."),
        ("h", "1. Base purchases on campus demand"),
        ("p", "Training compute is recorded for only 41 of 111 releases in 2025 and 26 of 103 through "
              "November 10, 2026. The segmented trend projects a 2030 median of 2.54 × 10<super>27</super> "
              "FLOP per reported model. A random walk with drift gives 3.75 × 10<super>26</super> FLOP. "
              "Use both projections to test how well the university could accommodate a few large jobs."),
        ("p", "Each quarter, the computing service should ask project leads how many GPU-hours they need "
              "by hardware type. Estimate the annual budget in local currency as"),
        ("eq", "B = Σ<sub>i</sub> N<sub>i</sub> H<sub>i</sub> R<sub>i</sub> + B<sub>other</sub>."),
        ("p", "For GPU type i, multiply the number of projects N<sub>i</sub> by their mean annual GPU-hours "
              "H<sub>i</sub> on that hardware and the rate R<sub>i</sub> per GPU-hour. Add storage and operating "
              "costs outside those rates once. Compare billed hours with the plan quarterly and investigate "
              "queues before expanding capacity."),
        ("p", "Publish annual medians, maxima, record counts, reporting rates and prediction intervals for "
              "parameter count and training compute separately. Revisit the forecasts if an observed median "
              "falls outside its interval or reporting rates decline two years in a row."),
        ("h", "2. Make training records part of each grant"),
        ("p", "The catalog lacks 33.4% of parameter counts, 50.5% of training compute values and 83.7% "
              "of comparable costs. Compute is recorded for 236 of 350 open-weight releases and 213 of 498 "
              "non-open releases. Comparisons based on available records can therefore favor groups that "
              "report more often."),
        ("p", "Require every new pilot grant to file a short training record. Include total and active "
              "parameters, architecture, training stage, FLOP, tokens or other data units, hardware, "
              "duration and costs with the price year. Mark each value as measured, estimated, derived or "
              "unavailable. Record the method so that FLOP inferred from tokens cannot serve as independent "
              "evidence for the same token count."),
        ("p", "Accept confidential reports. Publish field completion rates, the share of measured compute "
              "values and form use among new grants. Aim for 100% adoption in year one.")
    ],
    [
        ("h", "3. Use scale to prioritize review and assess capability separately"),
        ("p", "In fivefold testing on 401 releases, compute and year identified all 44 frontier models with "
              "30 false alarms. The eight-variable model found 41 with 32 false alarms. In a later sample "
              "of 154 releases, the simpler rule found two more frontier cases but generated five more false "
              "alarms. Set the review threshold to match staff capacity and audit missed cases and false "
              "alarms each year."),
        ("p", "Ask reviewers to assess benchmarks, replication and downstream use alongside age- and "
              "field-adjusted citations. The adjusted open/non-open ratio for the geometric mean of citations "
              "plus one fell from 3.11 to 1.91 when we excluded models selected partly or solely for high "
              "citations. At 100 billion parameters the compute ratio was 0.69 (95% CI 0.37–1.28). "
              "Record access to weights, code and data separately. An open license alone cannot establish "
              "a compute saving."),
        ("h", "4. Open shared facilities to a wider range of institutions"),
        ("p", "Among releases with known affiliations, academic participation fell from 121/237 (51.1%) "
              "in 2015–19 to 70/328 (21.3%) in 2023–25. Of 1,082 models with country records, 168 involved "
              "multiple countries. The United States and China together accounted for 84.7% of fractional "
              "country credit among the 329 releases with known countries in 2023–25."),
        ("fig", "q5_affiliation.png", 174,
         "Figure 17. Academic and multinational participation among known records (A). Each model’s "
         "credit is split equally across its countries or assigned to the first country listed (B). "
         "The 2026 series ends on November 10."),
        ("p", "Reserve part of the pilot fund for compute vouchers and cross-university replication "
              "projects. Invite applications from teams with limited access to hardware and use peer review "
              "to allocate time. At month 12, compare the participating institutions, regional distribution, "
              "cross-border collaboration and actual GPU use with the pre-pilot baseline. Use the findings "
              "to decide on renewal."),
        ("p", "Thank you for your time and consideration."),
        ("signature", "Yours sincerely,<br/>{team}")
    ]
]
