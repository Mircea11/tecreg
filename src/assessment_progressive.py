"""Progressive orchestration over existing Assess rules, not a new legal classifier.

Unknown remains unknown. Dormant answers remain in the audit trail but cannot
activate obligations. No automatic exemption or compliance certificate.
"""
from assessment import Facts, classify
import re

ANNEX_POINTS = {"1(a)","1(b)","1(c)","2","3(a)","3(b)","3(c)","3(d)","4(a)","4(b)","5(a)","5(b)","5(c)","5(d)","6(a)","6(b)","6(c)","6(d)","6(e)","7(a)","7(b)","7(c)","7(d)","8(a)","8(b)"}

def valid_annex_point(value):
    return isinstance(value,str) and value.strip().lower().replace(" ","") in ANNEX_POINTS


BASE = ("intended_purpose", "ai_system", "gpai_model_provider")
ROLE = ("provider", "deployer")
SCREEN = ("prohibited_practice", "annex_i_product_or_safety_component", "annex_iii_match")
TRANSPARENCY = ("article_50_interaction", "article_50_synthetic", "article_50_emotion_biometric", "article_50_deepfake_public_interest")

def route(facts, context=None):
    f = dict(facts)
    c = dict(context or {})
    if not valid_annex_point(f.get("annex_iii_point")):
        f.pop("annex_iii_point",None)
    v = {**f, **c}
    active = []
    def add(*keys):
        active.extend(k for k in keys if k not in active)
    def finish(stage, reason, terminal=False):
        missing = [k for k in active if v.get(k) is None or v.get(k) == ""]
        return {"stage":stage,"reason":reason,"terminal":terminal,
                "active_fields":active,"missing_fields":missing,
                "next_field":missing[0] if missing else None,
                "inactive_fields":sorted(set(v)-set(active))}
    add(*BASE)
    if f.get("in_scope") is False:
        active[:] = ["intended_purpose","in_scope"]
        return finish("outside_scope","Reported exclusion; review its legal basis. Other laws may apply.",True)
    if f.get("ai_system") is False and f.get("gpai_model_provider") is False:
        return finish("not_ai","Neither an AI system nor provision of a GPAI model is reported. Other laws may apply.",True)
    if any(v.get(k) is None or v.get(k)=="" for k in BASE):
        return finish("identify","Identify the system and model-provider activity before assessing legal scope.")
    add("in_scope")
    if f.get("in_scope") is not True:
        return finish("scope","Clarify territorial and material applicability and exclusions.")
    if f.get("ai_system") is True:
        add(*ROLE)
        if any(f.get(k) is None for k in ROLE):
            return finish("roles","Identify the organisation's role before mapping duties.")
        add("prohibited_practice")
        if f.get("prohibited_practice") is True:
            if f.get("gpai_model_provider") is True:
                add("systemic_risk","model_placed_on_market_date")
            return finish("critical","Reported prohibited-practice indicator. Identify the specific practice and exceptions before proceeding.",True)
        if f.get("prohibited_practice") is None:
            return finish("prohibition","Screen intended uses before assessing other duties.")
        add("annex_i_product_or_safety_component","annex_iii_match")
        if f.get("annex_i_product_or_safety_component") is True:
            add("annex_i_third_party_required")
        if f.get("annex_iii_match") is True:
            add("annex_iii_point","profiling")
            if f.get("profiling") is not True:
                add("no_significant_risk_or_material_influence")
                if f.get("no_significant_risk_or_material_influence") is not False:
                    add("article_6_3_condition")
        if any(v.get(k) is None or v.get(k)=="" for k in active):
            return finish("risk_screen","Resolve relevant high-risk routes; unrelated branches stay dormant.")
        add("personal_data_processed")
        if f.get("provider") is True:
            add("article_50_interaction","article_50_synthetic")
        if f.get("deployer") is True:
            add("article_50_emotion_biometric","article_50_deepfake_public_interest")
        # A feature is a trigger candidate, not proof that exceptions are absent.
        if any(c.get(k) is True for k in TRANSPARENCY if k in active):
            add("article_50_trigger")
        if c.get("article_50_synthetic") is True and f.get("provider") is True:
            add("system_placed_on_market_date")
        classification=classify(Facts(**{k:x for k,x in f.items() if k in active and x is not None}))
        if classification["high_risk_routes"] and f.get("deployer") is True:
            add("controls_input_data")
            if "article_6_2_annex_III" in classification["high_risk_routes"]:
                add("public_body_or_private_public_service")
    if f.get("gpai_model_provider") is True:
        add("systemic_risk","model_placed_on_market_date")
    return finish("obligations","Review only the activated duties and missing evidence.")

def project_review(facts, context=None):
    state=route(facts,context)
    active=set(state["active_fields"])
    f={k:v for k,v in facts.items() if k in active}
    if not valid_annex_point(f.get("annex_iii_point")):
        f.pop("annex_iii_point",None)
    elif "annex_iii_point" in f:
        f["annex_iii_point"]=f["annex_iii_point"].strip().lower().replace(" ","")
    c={k:v for k,v in (context or {}).items() if k in active}
    if state["stage"]=="not_ai":
        f["in_scope"]=False
    if state["stage"] in {"identify","scope"}:
        f.pop("in_scope",None)
    # Derive a negative feature-screen result only when all relevant feature\n    # questions are explicitly answered negatively, not from missing data.\n    features = [k for k in TRANSPARENCY if k in active]\n    if features and all(c.get(k) is False for k in features) and f.get("provider") is not None and f.get("deployer") is not None:\n        f["article_50_trigger"] = False\n    # Critical screening ends system questions; preserve an independently
    # reported model-provider role for subsequent model-specific review.
    return state,f,c
