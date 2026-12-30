"""One line for each economy that the tests of the graphs use. Every graph of a model opens for every one of its lines."""

ECONOMIES = {
    "ramsey": [
        "pm.ramsey()", "pm.ramsey(k0=8)", "pm.ramsey(k0=60)", "pm.ramsey().change(discount_rate=0.03)", "pm.ramsey().change(discount_rate=0.06, lasts=10)",
        "pm.ramsey().change(productivity=1.2, begins=10)", "pm.ramsey().change(k0=12)", "pm.ramsey(k0=8).change(intertemporal_elasticity=0.3)",
        "pm.ramsey(depreciation_rate=0.05)", "pm.ramsey().change(depreciation_rate=0.03, population_growth=0, capital_share=0.4)", "pm.ramsey(population_growth=0)",
        "pm.ramsey(labor_share=0.6).change(labor_share=0.7, productivity=0.8)", "pm.ramsey(k0=2, intertemporal_elasticity=3).change(population_growth=0.02)",
        "pm.learn.ramsey(TYPED)", "pm.learn.ramsey(TYPED).change(rho=0.03)", "pm.learn.ramsey(TYPED.replace('- n k', '- n k - 0.1'))",
    ],
}  # fmt: skip
REAL = [
    'pm.ramsey(country="South Korea", start=1970)', 'pm.ramsey(country="Bolivia")', 'pm.ramsey(country="United States").change(discount_rate=0.03)',
    'pm.ramsey(country="Japan", start=1960, end=1990, discount_rate=0.05)',
]  # fmt: skip
DATA = [
    "pm.consumption_growth_and_interest_rate()", "pm.consumption_growth_and_interest_rate(start=1980, average=5)",
    "pm.consumption_growth_and_interest_rate(end=1990, intertemporal_elasticity=0.5, discount_rate=1)",
]  # fmt: skip
TYPED = """
    α = 2/3, ρ = 0.04, n = 0.01, σ = 1, A = 1, k0 = 8
    y = A k^(1 - α)
    r = (1 - α) A k^(-α)
    dk/dt = y - n k - c
    dc/dt = σ c (r - ρ)
"""
