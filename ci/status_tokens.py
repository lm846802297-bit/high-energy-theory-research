"""Least-privilege status-token selection for registered source repositories."""

STATUS_TOKEN_ENV = {
    "lm846802297-bit/ColliderAgent": "TOKEN_COLLIDER_AGENT",
    "lm846802297-bit/axial-vector": "TOKEN_AXIAL_VECTOR",
    "lm846802297-bit/non-gaussian-multiparticle-production": "TOKEN_NON_GAUSSIAN_MULTIPARTICLE_PRODUCTION",
    "lm846802297-bit/off-shell-vector-polarization": "TOKEN_OFF_SHELL_VECTOR_POLARIZATION",
    "lm846802297-bit/radiative-dark-matter-nuclear-currents": "TOKEN_RADIATIVE_DARK_MATTER_NUCLEAR_CURRENTS",
    "lm846802297-bit/three-layer-fick-diffusion": "TOKEN_THREE_LAYER_FICK_DIFFUSION",
    "lm846802297-bit/xsm-electroweak-transition": "TOKEN_XSM_ELECTROWEAK_TRANSITION",
}

LEGACY_STATUS_TOKEN_ENV = {
    "lm846802297-bit/three-layer-fick-diffusion": "TOKEN_LEGACY",
}


def get_status_token(repository, environ):
    """Return only the token assigned to this repository, or an empty string."""
    token_name = STATUS_TOKEN_ENV.get(repository)
    if token_name is None:
        return ""
    token = environ.get(token_name, "")
    if token:
        return token
    legacy_name = LEGACY_STATUS_TOKEN_ENV.get(repository)
    return environ.get(legacy_name, "") if legacy_name else ""
