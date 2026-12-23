"""Exercise the installed component on the disposable local Joomla CI site."""
import re

import requests
from bs4 import BeautifulSoup

ADMIN = 'http://127.0.0.1:8080/administrator/index.php'
CONFIG = ADMIN + '?option=com_webwinkelkeur'
client = requests.Session()


def page(url):
    response = client.get(url, timeout=15)
    response.raise_for_status()
    return BeautifulSoup(response.content, 'html.parser')


def token(form):
    return form.find('input', type='hidden', attrs={'name': re.compile('^[0-9a-f]{32}$')})['name']


login = page(ADMIN).select_one('input[name=username]').find_parent('form')
fields = {i['name']: i.get('value', '') for i in login.select('input[type=hidden][name]')}
fields.update(username='tester', passwd='Testing-Only-123')
client.post(ADMIN, data=fields, timeout=15).raise_for_status()

for task, shop in [('apply', '101'), ('save', '102')]:
    form = page(CONFIG).select_one('form#adminForm')
    fields = {'task': task, 'webwinkelkeur_wwk_shop_id': shop, token(form): '1'}
    client.post(CONFIG, data=fields, timeout=15).raise_for_status()
    assert page(CONFIG).select_one('#wwk-shop-id')['value'] == shop, task
    print(task, 'with valid token persisted')

    for case in ('missing', 'invalid'):
        fields = {'task': task, 'webwinkelkeur_wwk_shop_id': '103'}
        if case == 'invalid':
            fields['0' * 32] = '1'
        response = client.post(CONFIG, data=fields, allow_redirects=False, timeout=15)
        assert response.status_code == 403, (task, case, response.status_code)
        assert page(CONFIG).select_one('#wwk-shop-id')['value'] == shop, (task, case)
        print(task, 'with', case, 'token rejected; settings unchanged')
