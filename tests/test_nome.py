"""Testes do gerador de nomes fictícios (ADR 0018)."""

import inspect
import random

import pytest
from hypothesis import given
from hypothesis import strategies as st

from pybrdocs import nome
from pybrdocs._name_data import (
    FEMALE_FIRST_NAMES,
    MALE_FIRST_NAMES,
    PARTICLES,
    SURNAMES,
)

ALL_FIRST = set(FEMALE_FIRST_NAMES) | set(MALE_FIRST_NAMES)
SURNAME_SET = set(SURNAMES)
PARTICLE_WORDS = {"da", "das", "de", "do", "dos"}


def _surnames_of(full: str, first_names: int) -> list[str]:
    # Remove os nomes do início e as partículas: sobra só os sobrenomes.
    words = full.split(" ")[first_names:]
    return [w for w in words if w not in PARTICLE_WORDS]


# --- dados embutidos ------------------------------------------------------


@pytest.mark.parametrize("names", [FEMALE_FIRST_NAMES, MALE_FIRST_NAMES, SURNAMES])
def test_lists_have_200_distinct_capitalized_names(names):
    assert len(names) == 200
    assert len(set(names)) == 200
    for name in names:
        assert name == name.strip()
        assert " " not in name
        assert name[0].isupper()
        assert name[1:] == name[1:].lower()


def test_lists_follow_ibge_ranking_top():
    # Os primeiros do ranking do Censo 2022 (API do IBGE, 2026-12-16).
    assert FEMALE_FIRST_NAMES[:3] == ("Maria", "Ana", "Francisca")
    assert MALE_FIRST_NAMES[:3] == ("José", "João", "Antônio")
    assert SURNAMES[:5] == ("Silva", "Santos", "Oliveira", "Souza", "Pereira")


def test_first_names_do_not_overlap_between_sexes():
    assert set(FEMALE_FIRST_NAMES).isdisjoint(MALE_FIRST_NAMES)


def test_surnames_exclude_first_names_and_suffixes():
    assert SURNAME_SET.isdisjoint(ALL_FIRST)
    for word in ("Júnior", "Junior", "Filho", "Neto", "Sobrinho", "Maria", "José"):
        assert word not in SURNAME_SET


def test_particles_only_for_known_surnames():
    assert set(PARTICLES) <= SURNAME_SET
    assert set(PARTICLES.values()) <= PARTICLE_WORDS
    assert PARTICLES["Santos"] == "dos"
    assert PARTICLES["Silva"] == "da"


# --- first_name -----------------------------------------------------------


@pytest.mark.parametrize(
    ("sex", "pool"), [("F", FEMALE_FIRST_NAMES), ("M", MALE_FIRST_NAMES)]
)
def test_first_name_by_sex(sex, pool):
    rng = random.Random(0)
    assert all(nome.first_name(sex=sex, rng=rng) in pool for _ in range(300))


def test_first_name_without_sex_uses_both_lists():
    rng = random.Random(0)
    drawn = {nome.first_name(rng=rng) for _ in range(300)}
    assert drawn <= ALL_FIRST
    assert drawn & set(FEMALE_FIRST_NAMES)
    assert drawn & set(MALE_FIRST_NAMES)


def test_first_name_uses_global_random_by_default():
    random.seed(10)
    first = nome.first_name()
    random.seed(10)
    assert nome.first_name() == first


# --- last_name ------------------------------------------------------------


def test_last_name_with_and_without_particles():
    assert nome.last_name(rng=random.Random(174)) == "dos Santos"
    assert nome.last_name(particles=False, rng=random.Random(174)) == "Santos"
    assert nome.last_name(rng=random.Random(1)) == "Moreira"


def test_last_name_always_from_list():
    rng = random.Random(0)
    for _ in range(300):
        assert nome.last_name(particles=False, rng=rng) in SURNAME_SET


# --- full_name ------------------------------------------------------------


def test_full_name_default_shape():
    rng = random.Random(0)
    for _ in range(200):
        full = nome.full_name(rng=rng)
        assert full.split(" ")[0] in ALL_FIRST
        assert len(_surnames_of(full, 1)) == 2


def test_full_name_compound_first_names_share_sex():
    rng = random.Random(0)
    for _ in range(200):
        names = nome.full_name(first_names=3, rng=rng).split(" ")[:3]
        female = [n in FEMALE_FIRST_NAMES for n in names]
        assert all(female) or not any(female)


def test_full_name_without_particles():
    rng = random.Random(0)
    for _ in range(200):
        full = nome.full_name(particles=False, surnames=5, rng=rng)
        assert PARTICLE_WORDS.isdisjoint(full.split(" "))


def test_full_name_particle_only_before_its_surname():
    rng = random.Random(0)
    for _ in range(300):
        words = nome.full_name(surnames=6, rng=rng).split(" ")
        for i, word in enumerate(words):
            if word in PARTICLE_WORDS:
                assert PARTICLES[words[i + 1]] == word


def test_full_name_maximum_parts_uses_every_name_once():
    full = nome.full_name(first_names=200, surnames=200, sex="M", particles=False)
    words = full.split(" ")
    assert set(words[:200]) == set(MALE_FIRST_NAMES)
    assert set(words[200:]) == SURNAME_SET


def test_full_name_is_reproducible():
    kwargs = {"first_names": 2, "surnames": 3, "rng": random.Random(42)}
    first = nome.full_name(**kwargs)
    kwargs["rng"] = random.Random(42)
    assert nome.full_name(**kwargs) == first


def test_full_name_fixed_outputs():
    # Saída com semente é contrato (VERSIONAMENTO.md): se mudar, é QUEBRA.
    assert nome.full_name(rng=random.Random(2026)) == "Érica da Trindade Diniz"
    assert (
        nome.full_name(surnames=3, rng=random.Random(7))
        == "Ricardo Faria Vargas do Nascimento"
    )


@pytest.mark.parametrize("value", [0, -1, 201, 10**9])
@pytest.mark.parametrize("param", ["first_names", "surnames"])
def test_full_name_rejects_counts_out_of_range(param, value):
    with pytest.raises(ValueError, match=f"{param} deve estar entre 1 e 200"):
        nome.full_name(**{param: value})


@pytest.mark.parametrize("value", [True, 2.0, "2", None])
@pytest.mark.parametrize("param", ["first_names", "surnames"])
def test_full_name_rejects_counts_of_wrong_type(param, value):
    with pytest.raises(TypeError, match=f"{param} deve ser int"):
        nome.full_name(**{param: value})


# --- sex ------------------------------------------------------------------


@pytest.mark.parametrize("func", [nome.first_name, nome.full_name])
@pytest.mark.parametrize("value", ["X", "f", "m", "", "Feminino"])
def test_invalid_sex_raises_value_error(func, value):
    with pytest.raises(ValueError, match=r"^sex deve ser 'F', 'M' ou None\.$"):
        func(sex=value)


@pytest.mark.parametrize("func", [nome.first_name, nome.full_name])
@pytest.mark.parametrize("value", [1, b"F", ["F"]])
def test_sex_of_wrong_type_raises_type_error(func, value):
    with pytest.raises(TypeError, match=r"^sex deve ser 'F', 'M' ou None\.$"):
        func(sex=value)


@pytest.mark.parametrize("func", [nome.first_name, nome.last_name, nome.full_name])
def test_parameters_are_keyword_only(func):
    with pytest.raises(TypeError):
        func(1)


# --- propriedades ---------------------------------------------------------


@given(
    seed=st.integers(),
    first_names=st.integers(1, 200),
    surnames=st.integers(1, 200),
    sex=st.sampled_from(["F", "M", None]),
    particles=st.booleans(),
)
def test_full_name_properties(seed, first_names, surnames, sex, particles):
    full = nome.full_name(
        first_names=first_names,
        surnames=surnames,
        sex=sex,
        particles=particles,
        rng=random.Random(seed),
    )
    names = full.split(" ")[:first_names]
    lasts = _surnames_of(full, first_names)
    assert len(set(names)) == first_names
    assert set(names) <= ALL_FIRST
    assert len(lasts) == surnames
    assert len(set(lasts)) == surnames
    assert set(lasts) <= SURNAME_SET
    assert "  " not in full
    assert full == full.strip()


@pytest.mark.parametrize("name", nome.__all__)
def test_every_function_has_docstring_with_example(name):
    docstring = inspect.getdoc(getattr(nome, name)) or ""
    assert "Examples:" in docstring
    assert ">>>" in docstring
    assert "Complexidade" in docstring
