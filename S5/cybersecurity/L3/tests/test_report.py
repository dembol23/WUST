from pathlib import Path
import pytest
from lab4.config import Config
from lab4.cli import generate
from lab4.report.html import standalone

@pytest.fixture(scope='module')
def product(tmp_path_factory):
    folder=tmp_path_factory.mktemp('raw_lab4')
    result=generate(folder,Config(text_length=130,max_lag=65,benchmark_sample_kib=1,benchmark_repeats=1))
    return folder,result

def test_files(product):
    folder,result=product
    for f in ('raport.md','sprawozdanie.html','wyniki.json'):
        assert (folder/f).is_file()
    assert len(list((folder/'figury').glob('*.png')))==8
    assert result['benchmarks']['mode']=='quick'
    assert all(r['type'].startswith('ESTYMACJA') for r in result['benchmarks']['table'])
    assert not (folder/'wyniki_oaep.json').exists()

def test_report(product):
    folder,_=product
    report=(folder/'raport.md').read_text(encoding='utf-8')
    html=(folder/'sprawozdanie.html').read_text(encoding='utf-8')
    assert 'bez OAEP' in report
    assert 'determinist' in report.lower()
    assert 'unikalne' in report.lower()
    assert 'SZACUNKI' in report
    assert 'SHA-1' not in report
    assert 'Dodatkowy test 1.9' not in report
    assert html.count('data:image/png;base64,')==8
    assert 'rowspan="3"' in html and 'rowspan="4"' in html

def test_missing_image(tmp_path):
    with pytest.raises(FileNotFoundError):
        standalone('![missing](figury/missing.png)',tmp_path)
