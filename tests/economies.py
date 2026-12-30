"""One line for each economy that the tests of the graphs use. Every graph of a model opens for every one of its lines."""

import os

ONLINE = "PYMACRO103_DATA" in os.environ  # the data of institutions_and_income() are not in the library, so its tests need a copy of the folder

ECONOMIES = {
    "ramsey": [
        "pm.ramsey()", "pm.ramsey(k0=8)", "pm.ramsey(k0=60)", "pm.ramsey().change(discount_rate=0.03)", "pm.ramsey().change(discount_rate=0.06, lasts=10)",
        "pm.ramsey().change(productivity=1.2, begins=10)", "pm.ramsey().change(k0=12)", "pm.ramsey(k0=8).change(intertemporal_elasticity=0.3)",
        "pm.ramsey(depreciation_rate=0.05)", "pm.ramsey().change(depreciation_rate=0.03, population_growth=0, capital_share=0.4)", "pm.ramsey(population_growth=0)",
        "pm.ramsey(labor_share=0.6).change(labor_share=0.7, productivity=0.8)", "pm.ramsey(k0=2, intertemporal_elasticity=3).change(population_growth=0.02)",
        "pm.ramsey(productivity_growth=0.02)", "pm.ramsey().change(productivity_growth=0.02)", "pm.ramsey(productivity_growth=0.02, depreciation_rate=0.05, k0=2).change(intertemporal_elasticity=0.5)",
        "pm.ramsey(productivity_growth=0.02).change(productivity_growth=0.03, lasts=20)", "pm.learn.ramsey(TYPED)", "pm.learn.ramsey(TYPED).change(rho=0.03)", "pm.learn.ramsey(TYPED.replace('- n k', '- n k - 0.1'))",
    ],
    "solow": [
        "pm.solow()", "pm.solow(k0=2)", "pm.solow().change(saving_rate=0.3)", "pm.solow().change(saving_rate=0.3, lasts=10)", "pm.solow().change(population_growth=0.03, begins=10)", "pm.solow(k0=20).change(depreciation_rate=0.08)",
        "pm.solow(technology_growth=0.02)", "pm.solow().change(technology_growth=0.02)", "pm.solow(technology_growth=0.02, k0=1).change(saving_rate=0.4, productivity=1.3)", "pm.solow(saving_rate=0.5).change(saving_rate=0.3333)",
    ],
    "small_open_economy": [
        "pm.small_open_economy()", "pm.small_open_economy().change(productivity=0.9)", "pm.small_open_economy().change(productivity=0.9, lasts=5)", "pm.small_open_economy().change(productivity=1.2, begins=10)",
        "pm.small_open_economy().change(world_interest_rate=0.03, discount_rate=0.03)", "pm.small_open_economy(discount_rate=0.03, foreign_assets=-5).change(intertemporal_elasticity=0.5)", "pm.small_open_economy(discount_rate=0.045)",
    ],
    "ak": [
        "pm.ak()", "pm.ak().change(productivity=0.07)", "pm.ak(intertemporal_elasticity=0.5).change(discount_rate=0.05)", "pm.ak().change(discount_rate=0.05, lasts=10)", "pm.ak(intertemporal_elasticity=0.5).change(productivity=0.08, begins=10)", "pm.ak(k0=10).change(k0=20)",
    ],
    "learning_by_doing": ["pm.learning_by_doing()", "pm.learning_by_doing().change(discount_rate=0.05)", "pm.learning_by_doing(spillover=0.2)", "pm.learning_by_doing(capital_share=0.5, spillover=0.4).change(k0=60)"],
    "human_capital": [
        "pm.human_capital()", "pm.human_capital(k0=2)", "pm.human_capital().change(schooling_rate=0.15)", "pm.human_capital(human_capital_share=0.3)", "pm.human_capital(human_capital_share=0.3, k0=2, h0=8).change(saving_rate=0.3)",
        "pm.human_capital(human_capital_share=0.3).change(schooling_rate=0.2, lasts=15)",
    ],
    "poverty_trap": ["pm.poverty_trap()", "pm.poverty_trap(k0=12)", "pm.poverty_trap().change(saving_rate=0.3, lasts=15)", "pm.poverty_trap().change(saving_rate=0.3, lasts=25)", "pm.poverty_trap().change(saving_rate=0.3)", "pm.poverty_trap(k0=20).change(productivity=0.6)"],
    "expanding_varieties": ["pm.expanding_varieties()", "pm.expanding_varieties().change(population=1.5)", "pm.expanding_varieties().change(markup=1.2)", "pm.expanding_varieties(research_productivity=0.03).change(discount_rate=0.01)"],
    "quality_ladder": ["pm.quality_ladder()", "pm.quality_ladder().change(step_size=1.7)", "pm.quality_ladder(research_productivity=0.05, step_size=1.5)", "pm.quality_ladder().change(step_size=1.06)"],
    "semi_endogenous_growth": [
        "pm.semi_endogenous_growth()", "pm.semi_endogenous_growth().change(research_share=0.1)", "pm.semi_endogenous_growth().change(population_growth=0.02)", "pm.semi_endogenous_growth(ideas=2).change(difficulty=0.8)",
        "pm.semi_endogenous_growth().change(research_share=0.1, lasts=30)", "pm.semi_endogenous_growth().change(population_growth=0.005, begins=20)",
    ],
    "growth_accounting": ["pm.growth_accounting()", "pm.growth_accounting().change(capital_growth=6, capital_share=0.4)", "pm.growth_accounting(output_growth=-1, capital_growth=0.5, labor_growth=2).change(output_growth=1)"],
    "development_accounting": [
        "pm.development_accounting()", "pm.development_accounting().change(human_capital=1)", 'pm.development_accounting(3, 1.2, 1.4, compared_with="Chile")',
        "pm.development_accounting(1.01, 0.9, 1)", "pm.development_accounting(0.5, 0.4, 0.5).change(output_per_worker=0.9, capital_share=0.4)",
    ],
}  # fmt: skip
REAL = [
    'pm.solow(country="Bolivia")', 'pm.solow(country="South Korea", start=1970, technology_growth=0.02)', 'pm.human_capital(country="South Korea", human_capital_share=0.3)',
    'pm.ramsey(country="South Korea", start=1970)', 'pm.ramsey(country="Bolivia")', 'pm.ramsey(country="United States").change(discount_rate=0.03)',
    'pm.ramsey(country="South Korea", start=1970, productivity_growth=0.02)', 'pm.ramsey(country="Japan", start=1960, end=1990, discount_rate=0.05)',
    'pm.growth_accounting(country="Japan", start=1971, end=1990, labor_input="human capital")', 'pm.growth_accounting(country="China").change(capital_share=0.5)',
    'pm.development_accounting(country="Bolivia", compared_with="Chile", year=1990)', 'pm.development_accounting(country="South Korea").change(output_per_worker=1.2)',
]  # fmt: skip
DATA = [
    "pm.consumption_growth_and_interest_rate()", "pm.consumption_growth_and_interest_rate(start=1980, average=5)",
    "pm.consumption_growth_and_interest_rate(end=1990, intertemporal_elasticity=0.5, discount_rate=1)",
    "pm.income_since_1820()", 'pm.income_since_1820("Bolivia", start=1950)', "pm.long_run_growth()", 'pm.long_run_growth("Bolivia", periods=(1950, 1985, 2022))', "pm.convergence()", 'pm.convergence("OECD", start=1990)',
    "pm.convergence(conditional=True)", "pm.current_account()", 'pm.current_account("Bolivia", start=1990)', "pm.research_spending()", 'pm.research_spending("Mexico")', "pm.world_population()", "pm.world_population(until=1900)",
    "pm.augmented_solow()", 'pm.augmented_solow("OECD", 1960, 2000, human_capital="index")', "pm.augmented_solow(start=1960, end=1985)",
    *(["pm.institutions_and_income()", 'pm.institutions_and_income("without Africa", controls=["latitude"], country="India")'] if ONLINE else []),
]  # fmt: skip
TYPED = """
    α = 2/3, ρ = 0.04, n = 0.01, σ = 1, A = 1, k0 = 8
    y = A k^(1 - α)
    r = (1 - α) A k^(-α)
    dk/dt = y - n k - c
    dc/dt = σ c (r - ρ)
"""
