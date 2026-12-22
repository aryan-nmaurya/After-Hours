from hypothesis import given
from hypothesis import strategies as st

from apps.content.models import MaturityBucket
from apps.content.selector import compute_max_allowed_maturity
from apps.players.models import AgeBand, PlayerProfile


@given(
    ages=st.lists(
        st.one_of(st.none(), st.integers(min_value=6, max_value=70)),
        min_size=1,
        max_size=12,
    ),
    verified_flags=st.lists(st.booleans(), min_size=1, max_size=12),
)
def test_property_minor_or_unknown_never_allows_adult_mode(ages, verified_flags):
    players = []
    for idx, age in enumerate(ages):
        p = PlayerProfile(
            display_name=f"P{idx}",
            age=age,
            age_band=AgeBand.UNKNOWN if age is None else AgeBand.ADULT,
            adult_verified=verified_flags[idx % len(verified_flags)],
        )
        p.normalize_safety_fields()
        players.append(p)

    mode = compute_max_allowed_maturity(players)
    has_minor_or_unknown = any(a is None or a < 18 for a in ages)
    all_verified = all(p.adult_verified for p in players)

    if has_minor_or_unknown or not all_verified:
        assert mode != MaturityBucket.ADULT
    else:
        assert mode == MaturityBucket.ADULT
