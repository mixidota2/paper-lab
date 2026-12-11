"""Arithmetic for a synthetic fixed-shelf move over four weeks."""
from fractions import Fraction

A_SALES = 120_000
A_MARGIN = Fraction(1, 5)
B_MARGIN = Fraction(2, 5)
MOVE_COST = 12_000

def compare(b_sales_loss: int) -> dict[str, Fraction | int]:
    """Positive b_sales_loss denotes forgone pre-tax sales, not lost units."""
    if type(b_sales_loss) is not int or b_sales_loss < 0:
        raise ValueError("B sales loss must be a nonnegative whole-yen amount")
    a_delta = A_SALES * A_MARGIN
    b_delta = -b_sales_loss * B_MARGIN
    gross_delta = a_delta + b_delta
    return {
        "sales_change": A_SALES - b_sales_loss,
        "a_gross_change": a_delta,
        "b_gross_change": b_delta,
        "store_gross_change": gross_delta,
        "after_move_cost": gross_delta - MOVE_COST,
        "maximum_b_loss_for_break_even": (a_delta - MOVE_COST) / B_MARGIN,
    }
