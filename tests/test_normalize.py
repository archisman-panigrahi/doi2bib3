from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from doi2bib3.bibitem import format_bibtex_to_aps_bibitem
from doi2bib3.normalize import normalize_bibtex


@pytest.mark.imported
def test_normalize_bibtex_handles_unbraced_month_macro():
    raw = """@article{Nazaryan_2024,
 title={Nonlocal conductivity, continued fractions, and current vortices in electron fluids},
 volume={110},
 ISSN={2469-9969},
 url={http://dx.doi.org/10.1103/physrevb.110.045147},
 DOI={10.1103/physrevb.110.045147},
 number={4},
 pages={045147},
 journal={Physical Review B},
 publisher={American Physical Society (APS)},
 author={Nazaryan, Khachatur G. and Levitov, Leonid},
 year={2024},
 month=july
}
"""

    out = normalize_bibtex(raw)

    assert "@article{" in out
    assert "month = {July}" in out
    assert "journal = {Phys. Rev. B}" in out


def test_normalize_bibtex_replaces_unicode_title_whitespace():
    raw = """@article{Zhu_2003,
 title={Two impurities in a d-wave superconductor:\u2003Local density of states},
 author={Zhu, L. and Atkinson, W. A. and Hirschfeld, P. J.},
 journal={Physical Review B},
 year={2003},
 volume={67},
 pages={094508},
 url={https://doi.org/10.1103/PhysRevB.67.094508}
}
"""

    out = normalize_bibtex(raw)
    bibitem = format_bibtex_to_aps_bibitem(out)

    assert "superconductor: {Local} density of states" in out
    assert "\u2003" not in out
    assert "superconductor: Local density of states" in bibitem
    assert "\u2003" not in bibitem


def test_normalize_bibtex_replaces_em_dash_in_title():
    raw = """@article{Example_2026,
 title={A result\u2014with an em dash},
 author={Example, A.},
 journal={Example Journal},
 year={2026}
}
"""

    out = normalize_bibtex(raw)
    bibitem = format_bibtex_to_aps_bibitem(out)

    assert "result---with an em dash" in out
    assert "\u2014" not in out
    assert "result---with an em dash" in bibitem
    assert "\u2014" not in bibitem


def _normalized_title(title):
    out = normalize_bibtex(
        "@article{Example_2026,\n title={" + title + "},\n author={Example, A.},\n"
        " pages={1},\n year={2026}\n}\n"
    )
    return next(line for line in out.splitlines() if line.startswith(" title"))


def test_normalize_bibtex_replaces_en_dash_in_title():
    title = _normalized_title("Imaging using particle\u2013hole interference")

    assert "particle--hole interference" in title
    assert title.isascii()


def test_normalize_bibtex_en_dash_between_chemical_formulas():
    title = _normalized_title("Transport at LaAlO3\u2013SrTiO3 interfaces")

    assert r"_{3}$" in title
    assert "--" in title
    assert not any("--" in math for math in title.split("$")[1::2])
    assert title.isascii()


def test_normalize_bibtex_en_dash_inside_mathml_is_single_hyphen():
    title = _normalized_title(
        "Gap in <mml:math xmlns:mml='http://www.w3.org/1998/Math/MathML'>"
        "<mml:mi>a</mml:mi><mml:mtext>\u2013</mml:mtext><mml:mi>b</mml:mi>"
        "<mml:mo>\u2013</mml:mo><mml:mi>c</mml:mi></mml:math>"
    )

    assert r"$a\text{-}b-c$" in title


@pytest.mark.parametrize("hyphen", ["\u2010", "\u2011"])
def test_normalize_bibtex_replaces_unicode_hyphens(hyphen):
    raw = """@article{Example_2026,
 title={Non-equilibrium state},
 author={Sartre, Jean-Paul},
 journal={J. Non-Cryst. Solids},
 pages={11-12},
 year={2026}
}
""".replace("-", hyphen)

    out = normalize_bibtex(raw)

    assert out.isascii()
    assert "{Non-equilibrium} state" in out
    assert "Sartre, Jean-Paul" in out
    assert "J. Non-Cryst. Solids" in out
    assert "pages = {11--12}" in out


def test_normalize_bibtex_unicode_hyphen_in_chemical_formula():
    unicode_title = _normalized_title("Gap in YBa2Cu3O7\u2010\u03b4 films")

    assert unicode_title == _normalized_title("Gap in YBa2Cu3O7-\u03b4 films")
    assert r"_{7-\delta}$" in unicode_title


def test_normalize_bibtex_keeps_unicode_hyphen_in_url():
    out = normalize_bibtex(
        "@article{a,\n title={T},\n pages={1},\n url={https://example.org/a\u2010b}\n}\n"
    )

    assert "https://example.org/a\u2010b" in out


@pytest.mark.parametrize(
    ("full_name", "abbreviation"),
    [
        ("Journal of Robustness Reports", "J. Robust. Rep."),
        ("Journal of Social and Behavior Change", "J. Soc. Behav. Change"),
        ("Migration Politics", "Mig. Pol."),
        ("SciPost Astronomy", "SciPost Astro."),
        ("SciPost Astronomy Codebases", "SciPost Astro. Codebases"),
        ("SciPost Astronomy Core", "SciPost Astro. Core"),
        ("SciPost Chemistry", "SciPost Chem."),
        ("SciPost Chemistry Codebases", "SciPost Chem. Codebases"),
        ("SciPost Chemistry Core", "SciPost Chem. Core"),
        ("SciPost Commemorations", "SciPost Commem."),
        ("SciPost Physics", "SciPost Phys."),
        ("SciPost Physics Codebases", "SciPost Phys. Codebases"),
        ("SciPost Physics Community Reports", "SciPost Phys. Comm. Rep."),
        ("SciPost Physics Core", "SciPost Phys. Core"),
        ("SciPost Physics Lecture Notes", "SciPost Phys. Lect. Notes"),
        ("SciPost Physics Proceedings", "SciPost Phys. Proc."),
        ("SciPost Physics Reviews", "SciPost Phys. Rev."),
        ("SciPost Selections", "SciPost Sel."),
    ],
)
def test_normalize_bibtex_abbreviates_scipost_journals(full_name, abbreviation):
    raw = f"""@article{{Example_2026,
 title={{An example article}},
 author={{Doe, Jane}},
 journal={{{full_name}}},
 year={{2026}}
}}
"""

    out = normalize_bibtex(raw)

    assert f"journal = {{{abbreviation}}}" in out


@pytest.mark.parametrize(
    ("full_name", "abbreviation"),
    [
        ("AIP Advances", "AIP Adv."),
        ("APL Bioengineering", "APL Bioeng."),
        ("Applied Physics Letters", "Appl. Phys. Lett."),
        ("The Journal of Chemical Physics", "J. Chem. Phys."),
        ("Review of Scientific Instruments", "Rev. Sci. Instrum."),
        ("Journal of Vacuum Science & Technology A", "J. Vac. Sci. Technol. A"),
        ("Matter and Radiation at Extremes", "Matter Radiat. Extremes"),
    ],
)
def test_normalize_bibtex_abbreviates_aip_journals(full_name, abbreviation):
    raw = f"""@article{{Example_2026,
 title={{An example article}},
 author={{Doe, Jane}},
 journal={{{full_name}}},
 year={{2026}}
}}
"""

    out = normalize_bibtex(raw)

    expected = abbreviation.replace("&", r"\&")
    assert f"journal = {{{expected}}}" in out


def test_normalize_bibtex_encodes_real_accented_article_metadata():
    raw = """@article{Florencio_2015,
 title={Enmeshed bodies, impossible touch: The object-oriented world of Pina Bausch's Café Müller},
 author={Florêncio, João},
 journal={Performance Research},
 year={2015},
 volume={20},
 number={2},
 pages={53--59},
 url={https://doi.org/10.1080/13528165.2015.1026719}
}
"""

    out = normalize_bibtex(raw)

    assert "@article{Florencio_enmeshed_2015," in out
    assert "author = {Flor\\^{e}ncio, Jo{\\~a}o}" in out
    assert "{Caf\\'{e}} {M\\\"{u}ller}" in out


def test_tilde_in_names_is_not_a_bibtex_word_separator():
    raw = """@article{test, author={Henriques, João C. G. and Peña, Joa\u0303o},
 title={São Paulo}, year={2022}}"""
    out = normalize_bibtex(raw)
    assert r"author = {Henriques, Jo{\~a}o C. G. and Pe{\~n}a, Jo{\~a}o}" in out
    assert r"S\~{a}o" in out


def test_normalize_bibtex_encodes_real_accented_booktitle_metadata():
    raw = """@inproceedings{Dennert_2013,
 title={Advanced concepts for flexible data integration in heterogeneous production environments},
 author={Dennert, Alexander and Garcia Izaguirre Montemayor, Jorge and Krause, Jakob and Hesse, Stefan and Martinez Lastra, Jose L. and Wollschlaeger, Martin},
 booktitle={11th IFAC Workshop on intelligent manufacturing systems, The international federation of automatic control, May 22-24, 2013. São Paulo, Brazil},
 year={2013},
 pages={348--353},
 url={https://doi.org/10.3182/20130522-3-BR-4036.00047}
}
"""

    out = normalize_bibtex(raw)

    assert "@inproceedings{Dennert_advanced_2013," in out
    assert "S\\~{a}o Paulo" in out


def test_normalize_bibtex_protects_only_surnames_and_normalizes_thin_spaces():
    raw = """@article{example,
 title={Example},
 author={M\\'{e}asson, M.-A. and Zhong, R.\u2009D. and Gu, G.\u2009D.},
 year={2015}
}
"""

    out = normalize_bibtex(raw, mbox=True)

    assert r"author = {\mbox{M\'{e}asson}, M.-A. and " in out
    assert r"\mbox{Zhong}, R. D. and \mbox{Gu}, G. D.}" in out
    bibitem = format_bibtex_to_aps_bibitem(out, mbox=True)
    assert r"M.-A. \mbox{M\'{e}asson}" in bibitem
    assert "R. D. \\mbox{Zhong}" in bibitem
    assert r"\mbox{\mbox" not in bibitem


def test_normalize_bibtex_converts_inline_mathml_title_to_latex():
    raw = """@article{Zhang_2026,
 title={Evidence of Chiral Fermion Edge Modes through Geometric Engineering of Thermal Hall Effect in
<mml:math xmlns:mml=“http://www.w3.org/1998/Math/MathML” display=“inline”>
<mml:mrow>
<mml:mi>α</mml:mi>
<mml:mtext>−</mml:mtext>
<mml:msub>
<mml:mrow>
<mml:mi>RuCl</mml:mi>
</mml:mrow>
<mml:mrow>
<mml:mn>3</mml:mn>
</mml:mrow>
</mml:msub>
</mml:mrow>
</mml:math>},
 author={Zhang, Heda},
 journal={Physical Review Letters},
 year={2026},
 url={https://doi.org/10.1103/rn48-7j6y}
}
"""

    out = normalize_bibtex(raw)

    assert "<mml:" not in out
    assert r"$\alpha\text{-}{\mathrm{RuCl}}_{3}$" in out
    assert "http://www.w3.org" not in out


def test_normalize_bibtex_converts_unprefixed_mathml_in_titles():
    title = _normalized_title(
        "Comparing <math><mi>x</mi></math> and "
        "<math xmlns='http://www.w3.org/1998/Math/MathML'>"
        "<msup><mi>x</mi><mn>2</mn></msup></math>"
    )

    assert "{Comparing} $x$ and ${x}^{2}$" in title


def test_normalize_bibtex_preserves_upright_mathml_chemical_elements():
    raw = """@article{Tennakoon_2017,
 title={Elasticity of <mml:math xmlns:mml="http://www.w3.org/1998/Math/MathML"><mml:mrow><mml:mi>Pb</mml:mi><mml:mo>[</mml:mo><mml:mo>(</mml:mo><mml:mi mathvariant="normal">M</mml:mi><mml:msub><mml:mi mathvariant="normal">g</mml:mi><mml:mn>0.33</mml:mn></mml:msub><mml:mi mathvariant="normal">N</mml:mi><mml:msub><mml:mi mathvariant="normal">b</mml:mi><mml:mn>0.67</mml:mn></mml:msub><mml:mo>)</mml:mo><mml:msub><mml:mn>1</mml:mn><mml:mrow><mml:mn>1</mml:mn><mml:mo>−</mml:mo><mml:mi>x</mml:mi></mml:mrow></mml:msub><mml:mi mathvariant="normal">T</mml:mi><mml:msub><mml:mi mathvariant="normal">i</mml:mi><mml:mi>x</mml:mi></mml:msub><mml:mo>]</mml:mo><mml:msub><mml:mi mathvariant="normal">O</mml:mi><mml:mn>3</mml:mn></mml:msub></mml:mrow></mml:math>},
 author={Tennakoon, Sumudu},
 journal={Physical Review B},
 year={2017}
}
"""

    out = normalize_bibtex(raw)

    for element_letter in "MgNbTiO":
        assert rf"\mathrm{{{element_letter}}}" in out
    assert r"\mathrm{Pb}" in out
    assert r"\mathrm{x}" not in out


def test_normalize_bibtex_subscripts_plain_text_chemical_formula_title():
    raw = """@article{Tromp_2023,
 title={Puddle formation and persistent gaps across the non-mean-field breakdown of superconductivity in overdoped (Pb,Bi)2Sr2CuO6+δ},
 author={Tromp, Willem O.},
 journal={Nature Materials},
 year={2023},
 url={https://doi.org/10.1038/s41563-023-01497-1}
}
"""

    out = normalize_bibtex(raw)

    assert "({Pb},{Bi})2{Sr2CuO6}+δ" not in out
    assert (
        r"$(\mathrm{Pb},\mathrm{Bi})_{2}\mathrm{Sr}_{2}\mathrm{Cu}\mathrm{O}_{6+\delta}$"
        in out
    )


def test_normalize_bibtex_inserts_space_before_inline_math_title():
    raw = r"""@article{Zhang_2014,
 title={Observation of Momentum-Confined In-Gap Impurity State in${\mathrm{Ba}}_{0.6}{K}_{0.4}{\mathrm{Fe}}_{2}{\mathrm{As}}_{2}$: Evidence for Antiphase${s}_{±}$Pairing},
 author={Zhang, P.},
 journal={Physical Review X},
 year={2014},
 url={https://doi.org/10.1103/physrevx.4.031001}
}
"""

    out = normalize_bibtex(raw)

    assert r"in ${\mathrm{Ba}}_{0.6}{K}_{0.4}{\mathrm{Fe}}_{2}{\mathrm{As}}_{2}$" in out
    assert r"{Antiphase} ${s}_{\pm}$ {Pairing}" in out


def test_normalize_bibtex_converts_display_math_in_title_to_inline_math():
    raw = r"""@article{Tyner_2024,
 title={{Three-dimensional} $$ {\mathbb {Z}} $$ topological insulators without reflection symmetry},
 author={Tyner, Alexander C. and Juri\v{c}i\'{c}, Vladimir},
 journal={Scientific Reports},
 year={2024},
 url={https://doi.org/10.1038/s41598-024-54821-3}
}
"""

    out = normalize_bibtex(raw)

    assert r"$${\mathbb {Z}}$$" not in out
    assert r"$ {\mathbb {Z}} $" not in out
    assert r"${\mathbb {Z}}$" in out


def test_normalize_bibtex_converts_plus_minus_title_text_to_latex():
    raw = """@article{Example_2026,
 title={Critical temperature Tc+-2 K in a sample},
 author={Example, A.},
 journal={Physical Review B},
 year={2026},
 url={https://doi.org/10.1103/example}
}
"""

    out = normalize_bibtex(raw)

    assert r"{Tc} $\pm$ 2 {K}" in out


def test_normalize_bibtex_converts_plus_minus_inside_math_title():
    raw = r"""@article{Example_2026,
 title={Antiphase ${s}_{+-}$ pairing},
 author={Example, A.},
 journal={Physical Review B},
 year={2026},
 url={https://doi.org/10.1103/example}
}
"""

    out = normalize_bibtex(raw)

    assert r"${s}_{\pm}$ pairing" in out


def test_normalize_bibtex_escapes_ampersands_in_journal_names():
    raw = r"""@article{Delbroek_2026,
 title={Effects on stars},
 author={Delbroek, L.},
 journal={Astronomy &amp; Astrophysics},
 year={2026},
 url={https://doi.org/10.1051/0004-6361/202660102}
}

@article{Example_2026,
 title={Social example},
 author={Example, A.},
 journal={Energy Research & Social Science},
 year={2026},
 url={https://doi.org/10.1103/example}
}

@article{Escaped_2026,
 title={Already escaped},
 author={Escaped, A.},
 journal={Politics \& Society},
 year={2026},
 url={https://doi.org/10.1103/escaped}
}
"""

    out = normalize_bibtex(raw)

    assert r"journal = {Astronomy \& Astrophysics}" in out
    assert r"journal = {Energy Research \& Social Science}" in out
    assert r"journal = {Politics \& Society}" in out
    assert r"\\&" not in out
    assert "&amp;" not in out


def test_normalize_bibtex_escapes_ampersands_in_titles():
    raw = r"""@article{Example_2026,
 title={R&D and energy &amp; society with politics \& policy},
 author={Example, A.},
 journal={Physical Review B},
 year={2026},
 url={https://doi.org/10.1103/example}
}
"""

    out = normalize_bibtex(raw)

    assert r"{R}\&{D} and energy \& society with politics \& policy" in out
    assert r"\\&" not in out
    assert "&amp;" not in out


def test_normalize_bibtex_escapes_percent_signs_in_titles():
    raw = r"""@article{Harlass_2024,
 title={Measurement report: 100% sustainable aviation fuel and already escaped 50\% fuel},
 author={Harlass, Theresa},
 journal={Atmospheric Chemistry and Physics},
 year={2024},
 url={https://doi.org/10.5194/acp-24-11807-2024}
}
"""

    out = normalize_bibtex(raw)

    assert r"100\% sustainable aviation fuel" in out
    assert r"50\% fuel" in out
    assert r"\\%" not in out


def test_normalize_bibtex_escapes_hash_signs_in_titles():
    raw = r"""@article{Example_2026,
 title={Sample #1 and already escaped sample \#2},
 author={Example, A.},
 journal={Physical Review B},
 year={2026},
 url={https://doi.org/10.1103/example}
}
"""

    out = normalize_bibtex(raw)

    assert r"{Sample} \#1" in out
    assert r"sample \#2" in out
    assert r"\\#" not in out


def test_normalize_bibtex_converts_html_italics_in_titles_to_latex():
    raw = """@article{Delbroek_2026,
 title={Effects on
<i>v</i>
sin
<i>i</i>
determinations of O stars},
 author={Delbroek, L.},
 journal={Astronomy &amp; Astrophysics},
 year={2026},
 url={https://doi.org/10.1051/0004-6361/202660102}
}
"""

    out = normalize_bibtex(raw)

    assert r"{Effects} on \textit{v} sin \textit{i} determinations" in out
    assert r"\textit{v}" in out
    assert r"\textit{i}" in out
    assert "<i>" not in out
    assert "</i>" not in out


def test_normalize_bibtex_converts_science_html_subscript_to_latex():
    raw = r"""@article{Hanaguri_2009,
 title={Coherence Factors in a High- \textit{T} <sub>c</sub> Cuprate Probed by Quasi-Particle Scattering Off Vortices},
 author={Hanaguri, T.},
 journal={Science},
 year={2009},
 url={https://doi.org/10.1126/science.1166138}
}
"""

    out = normalize_bibtex(raw)

    assert r"\textit{T}\textsubscript{c} {Cuprate}" in out
    assert "<sub" not in out.lower()
    assert "</sub>" not in out.lower()


def test_normalize_bibtex_converts_science_formula_subscripts_to_latex():
    raw = """@article{Hoffman_2002,
 title={Imaging Quasiparticle Interference in Bi <sub>2</sub> Sr <sub>2</sub> CaCu <sub>2</sub> O <sub>8+δ</sub>},
 author={Hoffman, J. E.},
 journal={Science},
 year={2002},
 url={https://doi.org/10.1126/science.1072640}
}
"""

    out = normalize_bibtex(raw)

    assert (
        r"$\mathrm{Bi}_{2}\mathrm{Sr}_{2}\mathrm{Ca}\mathrm{Cu}_{2}"
        r"\mathrm{O}_{8+\delta}$" in out
    )
    assert "<sub" not in out.lower()
    assert "</sub>" not in out.lower()


def test_normalize_bibtex_converts_html_superscript_to_latex():
    raw = """@article{Example_2026,
 title={A value in cm <sup>2</sup>},
 author={Example, A.},
 journal={Example Journal},
 year={2026}
}
"""

    out = normalize_bibtex(raw)

    assert r"cm\textsuperscript{2}" in out
    assert "<sup" not in out.lower()


def test_normalize_bibtex_fills_missing_thesis_school_from_publisher():
    raw = """@phdthesis{https://doi.org/10.13016/hepj-rmsu,
 doi = {10.13016/HEPJ-RMSU},
 url = {http://drum.lib.umd.edu/handle/1903/22117},
 author = {Liao, Wan-Ting},
 title = {Investigation of tunneling in superconductors},
 publisher = {Digital Repository at the University of Maryland},
 year = {2019}
}
"""

    out = normalize_bibtex(raw)

    assert "school = {University of Maryland}" in out
    assert "publisher" not in out


def test_normalize_bibtex_keeps_plain_thesis_publisher_as_school():
    raw = """@mastersthesis{Doe_2020,
 author = {Doe, Jane},
 title = {A masters thesis},
 publisher = {Energy Research & Social Science Institute},
 year = {2020}
}
"""

    out = normalize_bibtex(raw)

    assert r"school = {Energy Research \& Social Science Institute}" in out
    assert "publisher" not in out


def test_normalize_bibtex_prefers_existing_thesis_school():
    raw = """@phdthesis{Doe_2020,
 author = {Doe, Jane},
 title = {A thesis},
 school = {Massachusetts Institute of Technology},
 publisher = {MIT Libraries},
 year = {2020}
}
"""

    out = normalize_bibtex(raw)

    assert "school = {Massachusetts Institute of Technology}" in out
    assert "MIT Libraries" not in out


def test_normalize_bibtex_leaves_non_thesis_publisher_untouched():
    raw = """@article{Doe_2020,
 author = {Doe, Jane},
 title = {An article},
 journal = {Some Journal},
 publisher = {Digital Repository at the University of Maryland},
 year = {2020}
}
"""

    out = normalize_bibtex(raw)

    assert "publisher = {Digital Repository at the University of Maryland}" in out
    assert "school" not in out


@pytest.mark.imported
@pytest.mark.parametrize(
    "doi, raw, expected_id, expected_author_parts, expected_title_parts",
    [
        (
            "10.1103/RevModPhys.86.843",
            """@article{Englert_2014,
 title={Nobel Lecture: The BEH mechanism and its scalar boson},
 author={Englert, François},
 journal={Reviews of Modern Physics},
 publisher={American Physical Society (APS)},
 year={2014},
 month={July},
 volume={86},
 number={3},
 pages={843--850},
 url={https://doi.org/10.1103/RevModPhys.86.843}
}
""",
            "Englert_nobel_2014",
            ["Englert, Fran\\c{c}ois"],
            ["{Nobel}", "{BEH}"],
        ),
        (
            "10.1103/PhysRevE.78.031908",
            """@article{Englert_2008,
 title={Twenty-four near-instabilities of Caspar-Klug viruses},
 author={François Englert and Kasper Peeters and Anne Taormina},
 journal={Physical Review E},
 publisher={American Physical Society (APS)},
 year={2008},
 month={September},
 volume={78},
 number={3},
 pages={031908},
 url={https://doi.org/10.1103/PhysRevE.78.031908}
}
""",
            "Englert_twenty-four_2008",
            ["Fran\\c{c}ois Englert"],
            ["{Twenty-four}", "{Caspar-Klug}"],
        ),
        (
            "10.1038/s41567-022-01725-6",
            """@article{Taie_2022,
 title={Observation of antiferromagnetic correlations in an ultracold SU(N) Hubbard model},
 author={Taie, Shintaro and Ibarra-García-Padilla, Eduardo and Nishizawa, Naoki},
 journal={Nature Physics},
 publisher={Springer Science and Business Media LLC},
 year={2022},
 month={September},
 volume={18},
 number={11},
 pages={1356--1361},
 url={https://doi.org/10.1038/s41567-022-01725-6}
}
""",
            "Taie_observation_2022",
            ["Ibarra-Garc\\'{i}a-Padilla, Eduardo"],
            ["{SU}({N})", "{Hubbard}"],
        ),
        (
            "10.1126/science.aal1575",
            """@article{Sprau_2017,
 title={Discovery of orbital-selective Cooper pairing in FeSe},
 author={Sprau, P. O. and Böhmer, A. E. and Davis, J. C. Séamus},
 journal={Science},
 publisher={American Association for the Advancement of Science (AAAS)},
 year={2017},
 month={July},
 volume={357},
 number={6346},
 pages={75--80},
 url={https://doi.org/10.1126/science.aal1575}
}
""",
            "Sprau_discovery_2017",
            [
                "B\\\"{o}hmer, A. E.",
                "Davis, J. C. S\\'{e}amus",
            ],
            ["{Discovery}", "{Cooper}", "{FeSe}"],
        ),
    ],
)
def test_physics_doi_fixtures_encode_title_and_author_diacritics(
    doi, raw, expected_id, expected_author_parts, expected_title_parts
):
    out = normalize_bibtex(raw)

    assert f"@article{{{expected_id}," in out
    assert doi in out
    for author_part in expected_author_parts:
        assert author_part in out
    for title_part in expected_title_parts:
        assert title_part in out
