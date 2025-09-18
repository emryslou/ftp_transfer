from typing import Dict, List, Any
from getpass import getpass

class BaseConfig:
    type: str
    name: str

    config_data: Dict[str, Any] = {}

    plugins: List["BaseConfig"] = []

    __instances: Dict[str, Dict[str, "BaseConfig"]] = {}

    def __init__(self, name: str, config_data: Dict[str, Any] = {}, *args, **kwargs) -> None:
        self.name = name
        self.config_data = config_data

    @classmethod
    def create(cls, type: str, name: str, *args, **kwargs) -> "BaseConfig":
        if type in cls.__instances and name in cls.__instances[type]:
            return cls.__instances[type][name]
        
        if type not in cls.__instances:
            cls.__instances[type] = {}
        
        for plugin in cls.plugins:
            if plugin.type == type:
                instance = plugin(name, *args, **kwargs)
                cls.__instances[type][name] = instance
                return instance
        
        raise ValueError(f"Plugin {type} not found")

    def __init_subclass__(cls, *args, **kwargs) -> None:
        super().__init_subclass__(*args, **kwargs)
        cls.plugins.append(cls)
    
    def get_from_cls(self, title: str = None, update: bool = False) -> dict:
        print("=" * 50)
        if title:
            print("| "+ title)
        else:
            print("| " + self.type + "-" + self.name)
        print("=" * 50)

        if self.config_data and not update:
            return self.config_data
        
        for item in self.config_config:
            while True:
                try:
                    show_by = item.get("showBy", None)
                    if show_by:
                        if show_by["key"] not in self.config_data:
                            break
                        if show_by["validator"] == "eq":
                            if self.config_data[show_by["key"]] != show_by["value"]:
                                break
                        elif show_by["validator"] == "ne":
                            if self.config_data[show_by["key"]] == show_by["value"]:
                                break
                        elif show_by["validator"] == "in":
                            if self.config_data[show_by["key"]] not in show_by["value"]:
                                break
                        elif show_by["validator"] == "not_in":
                            if self.config_data[show_by["key"]] in show_by["value"]:
                                break
                        elif show_by["validator"] == "gt":
                            if self.config_data[show_by["key"]] <= show_by["value"]:
                                break
                        elif show_by["validator"] == "lt":
                            if self.config_data[show_by["key"]] >= show_by["value"]:
                                break
                        elif show_by["validator"] == "ge":
                            if self.config_data[show_by["key"]] < show_by["value"]:
                                break
                        elif show_by["validator"] == "le":
                            if self.config_data[show_by["key"]] > show_by["value"]:
                                break
                        elif show_by["validator"] == "contains":
                            if self.config_data[show_by["key"]] not in show_by["value"]:
                                break
                        elif show_by["validator"] == "not_contains":
                            if self.config_data[show_by["key"]] in show_by["value"]:
                                break
                        elif show_by["validator"] == "empty":
                            if self.config_data[show_by["key"]] and not self.config_data[show_by["key"]]:
                                break
                    required = item.get("required", False)
                    input_type = item.get("input_type", "str")
                    data_type = str(item.get("type", "str")).lower()
                    current_value = None
                    if update and (item["key"] in self.config_data):
                        current_value = self.config_data[item["key"]]
                    if input_type == "password":
                        if update and str(input(f"是否修改{item['name']}(Y[es]/N[o]): ")).strip().lower() != 'y':
                            break
                        passwd1 = getpass(item['description'] + '\n' + ("[必填]" if required else "[选填]") + item["name"] + ": ")
                        passwd2 = getpass(item['description'] + '\n' + ("[必填]" if required else "[选填]") + item["name"] + " (确认): ")
                        if passwd1 != passwd2:
                            print('*' * 20 + "\n两次输入密码不一致\n" + '*' * 20)
                            continue
                        value = passwd1
                    else:
                        current_value_hint = ""
                        if update:
                            if data_type in ['bool', 'boolean']:
                                current_value_hint = "(当前值: " + ('Yes' if current_value is True else 'No') + ')'
                            elif data_type in ['list', 'array']:
                                current_value_hint = f"当前值: " + ','.join(current_value)
                            elif data_type in ['str', 'string']:
                                current_value_hint = f"当前值: {current_value}"
                        input_hints = [
                            item['description'] + '\n',
                            ("[必填]" if required else "[选填]"),
                            item["name"],
                            current_value_hint,
                        ]
                        if data_type in ['bool', 'boolean']:
                            input_hints.append("(Y[es]/N[o]): ")
                            input_str = str(input(str(' '.join(input_hints)))).strip().lower()
                            value = input_str.startswith('y')
                        elif data_type in ['int', 'integer']:
                            value = int(input(item['description'] + '\n' + ("[必填]" if required else "[选填]") + item["name"] + current_value_hint + ": "))
                        elif data_type in ['float', 'real']:
                            value = float(input(item['description'] + '\n' + ("[必填]" if required else "[选填]") + item["name"] + current_value_hint + ": "))  
                        elif data_type in ['str', 'string']:
                            value = str(input(item['description'] + '\n' + ("[必填]" if required else "[选填]") + item["name"] + current_value_hint + ": "))
                        elif data_type in ['list', 'array']:
                            value = str(input(item['description'] + '\n' + ("[必填]" if required else "[选填]") + item["name"] + current_value_hint + "(多个用英文逗号隔开): ")).strip().split(',')
                            value = [v.strip() for v in value]
                        else:
                            value = str(input(item['description'] + '\n' + ("[必填]" if required else "[选填]") + item["name"] + current_value_hint + ": ")).strip()
                    if required and not value:
                        if update:
                            continue
                        print('*' * 20 + "\n必填项不能为空\n" + '*' * 20)
                        continue
                    self.config_data[item["key"]] = value
                    break
                except ValueError:
                    print("Invalid input, please try again")
        
        return self.config_data
    
    def update_from_cls(self, title: str = None) -> dict:
        return self.get_from_cls(title=title, update=True)
    
    def set_config_data(self, config_data: Dict[str, Any]) -> None:
        self.config_data = config_data

    def get_config_data(self) -> Dict[str, Any]:
        return self.config_data
