"""
Semantic validation of a parsed rule - a second visitor over the same tree.

The parser checks SYNTAX. The Validator checks MEANING against a particular
house, at the moment the rule is added, so mistakes are reported immediately
instead of when the rule fires:

  * every name in the condition is a known variable
  * the action is registered
  * the target is a device or a group
  * the number of values matches the action
  * every target device supports the action

It changes nothing: no device or variable is touched.
"""

from core.errors import UnknownVariableError, ValidationError
from core.language.interpreter import NodeVisitor, check_arguments, split_call
from core.registry import get_action


class Validator(NodeVisitor):
    def __init__(self, house):
        self.house = house

    def validate(self, rule) -> None:
        """Raise a SmartSimError subclass if the rule makes no sense."""
        self.visit(rule)

    def visit_Rule(self, node):
        self.visit(node.condition)
        self.visit(node.action)

    def visit_BinOp(self, node):
        self.visit(node.left)
        self.visit(node.right)

    def visit_Condition(self, node):
        self.visit(node.left)
        self.visit(node.right)

    def visit_Identifier(self, node):
        if self.house.has_variable(node.name):
            return
        hint = ""
        if node.name in self.house.devices or node.name in self.house.groups():
            hint = " (it is a device; conditions can only read variables)"
        raise UnknownVariableError(f"Unknown variable {node.name!r}{hint}")

    def visit_NumberLiteral(self, node):
        pass  # always valid

    def visit_TimeLiteral(self, node):
        pass  # the parser already checked the range

    def visit_Action(self, node):
        self.visit(node.call)

    def visit_FunctionCall(self, node):
        action = get_action(node.name)
        target, values = split_call(node)
        devices = self.house.resolve_targets(target)
        check_arguments(node.name, action, values)

        required = getattr(action, "requires", None)
        if required:
            for device in devices:
                if not hasattr(device, required):
                    raise ValidationError(
                        f"{device.device_id!r} does not support {node.name}()"
                    )

        for value in values:
            self.visit(value)
