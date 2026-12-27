"""Cálculos deterministas de los modelos de la Fase 1."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any

from openprocedures_es.engine.classify import ExpenseClassifier
from openprocedures_es.engine.money import Money
from openprocedures_es.engine.rules import RulesCatalog


class Phase1Models:
    """Liquida borradores de 036, 303, 130, 111, 115, 347 y 349."""

    @staticmethod
    def _in_period(fecha: str, year: int, period: str) -> bool:
        if not fecha or len(fecha) < 7:
            return False
        rec_year = int(fecha[0:4])
        month = int(fecha[5:7])
        if rec_year != year:
            return False
        quarters = {"1T": {1, 2, 3}, "2T": {4, 5, 6}, "3T": {7, 8, 9}, "4T": {10, 11, 12}}
        return month in quarters[period]

    @staticmethod
    def _ytd(fecha: str, year: int, period: str) -> bool:
        if not fecha or len(fecha) < 7:
            return False
        rec_year = int(fecha[0:4])
        month = int(fecha[5:7])
        if rec_year != year:
            return False
        last = {"1T": 3, "2T": 6, "3T": 9, "4T": 12}[period]
        return month <= last

    @staticmethod
    def modelo_303(
        issued: list[dict[str, Any]],
        received: list[dict[str, Any]],
        year: int,
        period: str,
        repo_root: Path,
    ) -> dict[str, Any]:
        rules = RulesCatalog.load_file(repo_root, "modelo_303.yaml")
        bases = {"0.04": Money.parse("0"), "0.10": Money.parse("0"), "0.21": Money.parse("0")}
        cuotas = {"0.04": Money.parse("0"), "0.10": Money.parse("0"), "0.21": Money.parse("0")}
        mod_base = Money.parse("0")
        mod_cuota = Money.parse("0")
        intra_base = Money.parse("0")
        ded_base = Money.parse("0")
        ded_cuota = Money.parse("0")
        inv_base = Money.parse("0")
        inv_cuota = Money.parse("0")
        for record in issued:
            if not Phase1Models._in_period(str(record.get("fecha")), year, period):
                continue
            if record.get("clave_349") in {"S", "E"}:
                intra_base += Money.parse(record.get("base_eur"))
                continue
            base = Money.parse(record.get("base_eur"))
            cuota = Money.parse(record.get("cuota_eur"))
            rate = f"{Money.parse(record.get('tipo_iva')):.2f}"
            if record.get("rectificativa") or base < 0:
                mod_base += base
                mod_cuota += cuota
                continue
            if rate in bases:
                bases[rate] += base
                cuotas[rate] += cuota
        for record in received:
            if not Phase1Models._in_period(str(record.get("fecha")), year, period):
                continue
            classified = ExpenseClassifier.classify(record, repo_root)
            if not classified["auto_deductible"]:
                continue
            if record.get("inversion"):
                inv_base += Money.parse(record.get("base_eur"))
                inv_cuota += Money.parse(record.get("cuota_eur"))
            else:
                ded_base += Money.parse(record.get("base_eur"))
                ded_cuota += Money.parse(record.get("cuota_eur"))
        boxes = {
            "01": Money.format(bases["0.04"]),
            "02": "4.00",
            "03": Money.format(cuotas["0.04"]),
            "04": Money.format(bases["0.10"]),
            "05": "10.00",
            "06": Money.format(cuotas["0.10"]),
            "07": Money.format(bases["0.21"]),
            "08": "21.00",
            "09": Money.format(cuotas["0.21"]),
            "14": Money.format(mod_base),
            "15": Money.format(mod_cuota),
            "28": Money.format(ded_base),
            "29": Money.format(ded_cuota),
            "30": Money.format(inv_base),
            "31": Money.format(inv_cuota),
            "59": Money.format(intra_base),
        }
        boxes["27"] = Money.format(
            Money.parse(boxes["03"])
            + Money.parse(boxes["06"])
            + Money.parse(boxes["09"])
            + Money.parse(boxes["15"])
        )
        boxes["45"] = Money.format(Money.parse(boxes["29"]) + Money.parse(boxes["31"]))
        boxes["46"] = Money.format(Money.parse(boxes["27"]) - Money.parse(boxes["45"]))
        boxes["64"] = boxes["46"]
        boxes["66"] = boxes["64"]
        boxes["69"] = boxes["66"]
        boxes["71"] = boxes["69"]
        return {
            "procedure": "es.aeat.303",
            "boxes": boxes,
            "verification_status": rules.get("verification_status", "unverified"),
            "citations": [item.get("source") for item in rules.get("citations") or []],
        }

    @staticmethod
    def modelo_130(
        issued: list[dict[str, Any]],
        received: list[dict[str, Any]],
        context: dict[str, Any],
        year: int,
        period: str,
        repo_root: Path,
    ) -> dict[str, Any]:
        rules = RulesCatalog.load_file(repo_root, "irpf.yaml")
        income = Money.parse("0")
        withholdings = Money.parse("0")
        expenses = Money.parse("0")
        yellow = []
        for record in issued:
            if Phase1Models._ytd(str(record.get("fecha")), year, period):
                income += Money.parse(record.get("base_eur"))
                withholdings += Money.parse(record.get("retencion_eur") or "0")
        for record in received:
            if not Phase1Models._ytd(str(record.get("fecha")), year, period):
                continue
            classified = ExpenseClassifier.classify(record, repo_root)
            if classified["auto_deductible"]:
                expenses += Money.parse(record.get("base_eur"))
            elif classified["risk_level"] == "yellow":
                yellow.append(record.get("composite_key"))
        net_before = income - expenses
        gdj_block = rules.get("gastos_dificil_justificacion") or {}
        if year == 2026 and period != "4T":
            gdj_rules = gdj_block.get("2026_pagos_1t_3t") or {}
        else:
            gdj_rules = gdj_block.get(str(year)) or {}
        gdj = Money.parse("0")
        if net_before > 0 and gdj_rules:
            gdj = Money.mul(net_before, gdj_rules.get("rate", "0"))
            cap = Money.parse(gdj_rules.get("annual_cap", "0"))
            if gdj > cap:
                gdj = cap
        expenses_total = expenses + gdj
        net = income - expenses_total
        rate = Money.parse((rules.get("modelo_130_rate") or {}).get("value", "0.20"))
        box04 = Money.mul(net, rate) if net > 0 else Money.parse("0")
        ytd = context.get("ytd_aggregates") or {}
        box05 = Money.parse(ytd.get("prior_130_payments_eur") or "0")
        box06 = withholdings + Money.parse(ytd.get("withholding_supported_eur") or "0")
        box07 = box04 - box05 - box06
        box12 = box07 if box07 > 0 else Money.parse("0")
        prior_net = Money.parse(ytd.get("prior_year_net_eur") or "0")
        box13 = Money.parse("0")
        for bracket in (rules.get("minoracion_130") or {}).get("brackets") or []:
            if prior_net <= Money.parse(bracket["max_prior_net"]):
                box13 = Money.parse(bracket["amount"])
                break
        box14 = box12 - box13
        boxes = {
            "01": Money.format(income),
            "02": Money.format(expenses_total),
            "03": Money.format(net),
            "04": Money.format(box04),
            "05": Money.format(box05),
            "06": Money.format(box06),
            "07": Money.format(box07),
            "12": Money.format(box12),
            "13": Money.format(box13),
            "14": Money.format(box14),
            "19": Money.format(box14),
        }
        return {
            "procedure": "es.aeat.130",
            "boxes": boxes,
            "gastos_dificil_justificacion": Money.format(gdj),
            "yellow_expenses": yellow,
            "verification_status": RulesCatalog.load_file(repo_root, "modelo_130.yaml").get(
                "verification_status", "unverified"
            ),
            "citations": [
                "Instrucciones AEAT modelo 130",
                "Artículo 30 Reglamento IRPF / DA 67ª LIRPF 2026",
            ],
            "gastos_dificil_justificacion_rule": {
                "rate": gdj_rules.get("rate"),
                "annual_cap": gdj_rules.get("annual_cap"),
                "period": period,
                "year": year,
            },
        }

    @staticmethod
    def modelo_111(received: list[dict[str, Any]], year: int, period: str, repo_root: Path) -> dict[str, Any]:
        rules = RulesCatalog.load_file(repo_root, "modelo_111.yaml")
        perceptores: set[str] = set()
        base = Money.parse("0")
        withheld = Money.parse("0")
        for record in received:
            if not Phase1Models._in_period(str(record.get("fecha")), year, period):
                continue
            if Money.parse(record.get("retencion_eur") or "0") <= 0:
                continue
            if str(record.get("categoria") or "") == "alquiler":
                continue
            perceptores.add(str(record.get("counterparty_hash")))
            base += Money.parse(record.get("base_eur"))
            withheld += Money.parse(record.get("retencion_eur"))
        boxes = {
            "07": str(len(perceptores)),
            "08": Money.format(base),
            "09": Money.format(withheld),
            "28": Money.format(withheld),
            "30": Money.format(withheld),
        }
        return {
            "procedure": "es.aeat.111",
            "boxes": boxes,
            "verification_status": rules.get("verification_status", "unverified"),
            "citations": [item.get("source") for item in rules.get("citations") or []],
        }

    @staticmethod
    def modelo_115(received: list[dict[str, Any]], year: int, period: str, repo_root: Path) -> dict[str, Any]:
        rules = RulesCatalog.load_file(repo_root, "modelo_115.yaml")
        rate = Money.parse(
            (RulesCatalog.load_file(repo_root, "retentions.yaml").get("rent_urban") or {}).get("general", "0.19")
        )
        perceptores: set[str] = set()
        base = Money.parse("0")
        withheld = Money.parse("0")
        review = []
        annual_by_landlord: dict[str, Any] = defaultdict(lambda: Money.parse("0"))
        threshold = Money.parse(
            ((rules.get("exemptions") or {}).get("annual_rent_threshold_eur")) or "900.00"
        )
        for record in received:
            if str(record.get("categoria") or "") != "alquiler":
                continue
            fecha = str(record.get("fecha") or "")
            if fecha.startswith(str(year)):
                annual_by_landlord[str(record.get("counterparty_hash") or "")] += Money.parse(
                    record.get("base_eur")
                )
            if not Phase1Models._in_period(fecha, year, period):
                continue
            perceptores.add(str(record.get("counterparty_hash")))
            line_base = Money.parse(record.get("base_eur"))
            base += line_base
            declared = Money.parse(record.get("retencion_eur") or "0")
            expected = Money.mul(line_base, rate)
            withheld += declared if declared > 0 else expected
            if declared and declared != expected:
                review.append("la retención de alquiler no coincide con el 19 por ciento de la base sin IVA")
        for digest, annual in sorted(annual_by_landlord.items()):
            if digest and annual <= threshold:
                review.append(
                    "posible exclusión de retención: rentas anuales no superiores a 900 euros; revisión humana"
                )
                break
        if perceptores:
            review.append(
                "las exclusiones IAE 861 y vivienda de empleados no se aplican solas; revisión humana"
            )
        boxes = {
            "01": str(len(perceptores)),
            "02": Money.format(base),
            "03": Money.format(withheld),
            "04": "0.00",
            "05": Money.format(withheld),
        }
        return {
            "procedure": "es.aeat.115",
            "boxes": boxes,
            "review": review,
            "verification_status": rules.get("verification_status", "unverified"),
            "citations": [item.get("source") for item in rules.get("citations") or []],
        }

    @staticmethod
    def modelo_347(
        issued: list[dict[str, Any]],
        received: list[dict[str, Any]],
        year: int,
        repo_root: Path,
    ) -> dict[str, Any]:
        rules = RulesCatalog.load_file(repo_root, "modelo_347.yaml")
        threshold = Money.parse(rules.get("threshold_eur"))
        totals: dict[str, Any] = defaultdict(lambda: Money.parse("0"))
        for record in issued + received:
            fecha = str(record.get("fecha") or "")
            if not fecha.startswith(str(year)):
                continue
            key = str(record.get("counterparty_hash") or "")
            if not key:
                continue
            totals[key] += Money.parse(record.get("total_eur"))
        quarterly: dict[str, dict[str, Any]] = defaultdict(
            lambda: {
                "1T": Money.parse("0"),
                "2T": Money.parse("0"),
                "3T": Money.parse("0"),
                "4T": Money.parse("0"),
            }
        )
        keys_seen: dict[str, set[str]] = defaultdict(set)
        for record in issued:
            fecha = str(record.get("fecha") or "")
            if not fecha.startswith(str(year)):
                continue
            key = str(record.get("counterparty_hash") or "")
            if not key:
                continue
            month = int(fecha[5:7]) if len(fecha) >= 7 else 0
            quarter = {1: "1T", 2: "1T", 3: "1T", 4: "2T", 5: "2T", 6: "2T", 7: "3T", 8: "3T", 9: "3T"}.get(
                month, "4T"
            )
            quarterly[key][quarter] += Money.parse(record.get("total_eur"))
            keys_seen[key].add("B")
        for record in received:
            fecha = str(record.get("fecha") or "")
            if not fecha.startswith(str(year)):
                continue
            key = str(record.get("counterparty_hash") or "")
            if not key:
                continue
            month = int(fecha[5:7]) if len(fecha) >= 7 else 0
            quarter = {1: "1T", 2: "1T", 3: "1T", 4: "2T", 5: "2T", 6: "2T", 7: "3T", 8: "3T", 9: "3T"}.get(
                month, "4T"
            )
            quarterly[key][quarter] += Money.parse(record.get("total_eur"))
            keys_seen[key].add("A")
        declared = []
        for key, amount in sorted(totals.items()):
            if amount > threshold:
                declared.append(
                    {
                        "counterparty_hash": key,
                        "importe_eur": Money.format(amount),
                        "claves_sugeridas": sorted(keys_seen.get(key) or []),
                        "desglose_trimestral": {
                            quarter: Money.format(quarterly[key][quarter])
                            for quarter in ("1T", "2T", "3T", "4T")
                        },
                    }
                )
        design = rules.get("record_design") or {}
        return {
            "procedure": "es.aeat.347",
            "threshold_eur": Money.format(threshold),
            "counterparties": declared,
            "record_design_verified": design.get("verification_status") == "verified",
            "file_generation": False,
            "verification_status": rules.get("verification_status", "unverified"),
            "citations": [item.get("source") for item in rules.get("citations") or []],
        }

    @staticmethod
    def modelo_349(
        issued: list[dict[str, Any]],
        received: list[dict[str, Any]],
        context: dict[str, Any],
        year: int,
        period: str,
        repo_root: Path,
    ) -> dict[str, Any]:
        rules = RulesCatalog.load_file(repo_root, "modelo_349.yaml")
        grouped: dict[tuple[str, str], Any] = defaultdict(lambda: Money.parse("0"))
        alerts = []
        for record in issued + received:
            if not Phase1Models._in_period(str(record.get("fecha")), year, period):
                continue
            key = str(record.get("clave_349") or "")
            if not key:
                continue
            if not context.get("roi_intracommunity"):
                alerts.append("hay operaciones 349 sin ROI activo")
            grouped[(key, str(record.get("counterparty_hash")))] += Money.parse(record.get("base_eur"))
        lines = [
            {"clave": clave, "counterparty_hash": digest, "base_eur": Money.format(amount)}
            for (clave, digest), amount in sorted(grouped.items())
        ]
        status = "blocked" if alerts else "draft"
        periodicity = rules.get("periodicity") or {}
        return {
            "procedure": "es.aeat.349",
            "status": status,
            "alerts": alerts,
            "lines": lines,
            "periodicity": {
                "verification_status": periodicity.get("verification_status", "unverified"),
                "decision": "human_review",
                "default": periodicity.get("default"),
                "quarterly_if_under_eur": periodicity.get("quarterly_if_under_eur"),
            },
            "verification_status": rules.get("verification_status", "unverified"),
            "citations": [item.get("source") for item in rules.get("citations") or []],
        }

    @staticmethod
    def modelo_036(context: dict[str, Any], repo_root: Path) -> dict[str, Any]:
        rules = RulesCatalog.load_file(repo_root, "modelo_036.yaml")
        obligations = list((rules.get("obligation_matrix") or {}).get("always_if_in_scope") or [])
        if context.get("pays_professional_withholding"):
            obligations.extend((rules.get("obligation_matrix") or {}).get("if_pays_professional_withholding") or [])
        if context.get("pays_urban_rent_withholding"):
            obligations.extend((rules.get("obligation_matrix") or {}).get("if_pays_urban_rent_withholding") or [])
        if context.get("roi_intracommunity"):
            obligations.extend((rules.get("obligation_matrix") or {}).get("if_roi_and_intracommunity") or [])
        obligations.extend((rules.get("obligation_matrix") or {}).get("if_counterparty_over_347_threshold") or [])
        phase1_boxes = rules.get("phase1_boxes") or {}
        suggested_boxes = ["510"]
        if context.get("pays_professional_withholding"):
            suggested_boxes.extend(["701", "721"])
        if context.get("pays_urban_rent_withholding"):
            suggested_boxes.extend(["702", "722"])
        return {
            "procedure": "es.aeat.036",
            "onboarding_questions": rules.get("onboarding_questions"),
            "obligations": obligations,
            "phase1_boxes": {
                "verification_status": phase1_boxes.get("verification_status", "unverified"),
                "suggested": suggested_boxes,
                "labels": phase1_boxes.get("boxes") or {},
            },
            "verification_status": "unverified",
            "citations": [item.get("source") for item in rules.get("citations") or []],
        }
