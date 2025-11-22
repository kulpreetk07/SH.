import json
import os
import secrets

from dotenv import load_dotenv

class config_manager:
    def __init__(self, instance_dir, debug=False, config_dir="config", config_file="config.json"):
        INIT_CONFIG = {
            "host": "127.0.0.1",
            "port": 5000,
            "debug": 'true'
        }
        try:
            self.config_dir = os.path.join(instance_dir, config_dir)
            self.config_file = os.path.join(self.config_dir, config_file)
            os.makedirs(self.config_dir, exist_ok=True)
            if (not os.path.isfile(self.config_file)):
                with open(self.config_file, "w") as file:
                    json.dump(INIT_CONFIG, file, indent=4)
        except Exception as e:
            print(f"ERR::CONFIG_MANAGER::{e}")
    
    def load_config(self):
        config_data = None
        try:
            with open(self.config_file, "r") as file:
                config_data = json.load(file)
            try:
                temp_data = config_data["debug"].lower().strip()
                if temp_data == "true":
                    config_data["debug"] == True
                else:
                    config_data["debug"] == False
            except:
                pass
        except Exception as e:
            print(f"ERR::CONFIG_MANAGER::ERR_DURING_LOADING_CONFIG::{e}")
        return config_data
    
class secret_manager:
    def __init__(self, instance_dir, secret_dir="secret", secret_file="secret.env"):
        SECRETS = [
            f"SECRET_KEY={secrets.token_hex(32)}"
        ]

        self.instance_dir = os.path.join(instance_dir, secret_dir)
        self.instance_file = os.path.join(self.instance_dir, secret_file)
        os.makedirs(self.instance_dir, exist_ok=True)
        try:
            if (not os.path.isfile(self.instance_file)):
                with open(self.instance_file, "w") as file:
                    file.writelines(SECRETS)
        except Exception as e:
            print(f"ERR::SECRET_MANAGER::{e}")

    def load_secrets(self):
        load_dotenv(self.instance_file)

    def add_secret(self, key, value):
        try:
            with open(self.instance_file, "a") as file:
                file.writelines([f"{key}={value}"])
            secret_manager.load_secrets() # reloading the secrets
        except Exception as e:
            print(f"ERR::SECRET_MANAGER::{e}")