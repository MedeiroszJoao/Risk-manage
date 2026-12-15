"""Algebra and critical-case diagnostics; not a proof of the global rates."""
import runpy
from pathlib import Path

import numpy as np
import pytest

# Supports the repository layout and a standalone copy for local checking.
script = Path(__file__).parents[1] / 'scripts/qem_singular_remainder.py'
if not script.exists():
    script = Path(__file__).with_name('qem_singular_remainder.py')
mod = runpy.run_path(str(script))
profile = mod['profile']
critical_constant = mod['critical_constant']
central_proxy = mod['central_proxy']


@pytest.mark.parametrize('delta', [4/3,1.5,2.0,3.0])
def test_cumulant_identity(delta):
    y=np.array([delta,delta+1,delta+10,delta+100])
    e,g=profile(y,delta)
    x=1-e
    assert np.allclose(4*x*y-2*x*x,4*y-2*delta)
    third=24*y*(x*x-1)-16*(x**3-delta)
    assert np.allclose(third,8*(1-delta)+g,rtol=1e-12,atol=1e-10)
    assert np.all(g>0)
    _,far=profile(np.array([1e8]),delta)
    assert far[0]*1e8 == pytest.approx(6*(delta-1)**2,rel=1e-7)


def test_critical_constants_and_proxy():
    assert critical_constant(.04)==pytest.approx(.0248214994861,rel=1e-9)
    assert critical_constant(0)==pytest.approx(.00149739385570,rel=1e-9)
    assert central_proxy(2048)<central_proxy(256)
    assert central_proxy(2048)>critical_constant(0)
