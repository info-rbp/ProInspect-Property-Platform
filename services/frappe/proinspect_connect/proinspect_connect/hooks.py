app_name = "proinspect_connect"
app_title = "ProInspect Connect"
app_publisher = "ProInspect"
app_description = "Technical API, integration and audit foundations"
app_license = "Proprietary"
required_apps = ["frappe"]

after_install = "proinspect_connect.setup.install.after_install"
after_migrate = "proinspect_connect.setup.install.after_migrate"
