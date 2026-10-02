from api_test.utils.yaml_loader import get_api_data, replace_vars

spec = get_api_data("auth_api.yaml", "login")

print("原始 headers:", repr(spec.get("headers")))

replaced = replace_vars(spec.get("headers") or {}, username="user01", password="123456")
print("替换后 headers:", repr(replaced))