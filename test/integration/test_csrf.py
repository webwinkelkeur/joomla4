import re

import pytest
from bs4 import BeautifulSoup


def config_form(admin, url):
    response = admin.get(url, timeout=15)
    response.raise_for_status()
    form = BeautifulSoup(response.content, 'html.parser').select_one('form#adminForm')
    assert form is not None
    return form


@pytest.mark.parametrize('task', ['save', 'apply'])
@pytest.mark.parametrize('token', ['valid', 'missing', 'invalid'])
def test_configuration_token(admin, config_url, task, token):
    form = config_form(admin, config_url)
    original = form.select_one('#wwk-shop-id')['value']
    # Always submit a different ID, even when running one case in isolation.
    new_id = '102' if original == '101' else '101'
    fields = {'task': task, 'webwinkelkeur_wwk_shop_id': new_id}
    if token == 'valid':
        csrf = form.find('input', type='hidden', attrs={'name': re.compile('^[0-9a-f]{32}$')})
        assert csrf is not None
        fields[csrf['name']] = '1'
    elif token == 'invalid':
        fields['0' * 32] = '1'

    # Save redirects to the dashboard. Check the controller response itself.
    response = admin.post(config_url, data=fields, allow_redirects=False, timeout=15)
    success_status = 303 if task == 'save' else 200
    assert response.status_code == (success_status if token == 'valid' else 403)
    saved = config_form(admin, config_url).select_one('#wwk-shop-id')['value']
    assert saved == (new_id if token == 'valid' else original)
