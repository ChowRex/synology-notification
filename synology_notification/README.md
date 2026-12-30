

1. Refer the code at `synology_notification/api/wecom.py`, create your own provider class in `synology_notification/api/provider.py`
2. The provider class **MUST** be a sub-class of `synology_notification.api._abstract.AbstractServiceProvider` and **MUST** implement methods below (required by `abc.ABC` class).
    - `required_header_keys`:  This is a class method, you should return a list of key string to validate your providers auth info from headers, such as token/oauth/password etc.
    - `send`:  This is the implementation of the specific method of sending a message, you should finish the whole sending work at here.
3. After you've done above, you should add your provider class into `synology_notification._verify.SupportedAPIProviders`, use `name_with_underscore = YourProviderClass` to join the providers enum.
4. Modify the [Configure System notification settings](#Configure System notification settings), change the `api=wecom_group_bot`to `api=name_with_underscore` and pass the auth info via headers settings.
5. 