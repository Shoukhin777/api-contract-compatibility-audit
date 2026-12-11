# Created and owned by Shoukhin.
import unittest
from tool import audit
def p(n="limit",t="integer",required=False,loc="query"):return dict(name=n,type=t,required=required,**{"in":loc})
def op(*params,path="/items",method="GET",success=None):return dict(path=path,method=method,parameters=list(params),success=[200] if success is None else success)
def run(a,b):return audit(dict(baseline=a,candidate=b))
def codes(r):return [x["code"] for x in r["findings"]]
class Tests(unittest.TestCase):
    def test_additive(self):self.assertTrue(run([op(p())],[op(p(),p("extra"),success=[200,204]),op(path="/other")])["passed"])
    def test_removed_operation(self):self.assertEqual(codes(run([op()],[])),["operation_removed"])
    def test_required(self):self.assertEqual(codes(run([op()],[op(p(required=True))])),["required_parameter_added"])
    def test_parameter_removed(self):self.assertEqual(codes(run([op(p())],[op()])),["parameter_removed"])
    def test_change(self):self.assertEqual(codes(run([op(p())],[op(p(t="string",required=True))])),["parameter_type_changed","parameter_became_required"])
    def test_response(self):self.assertEqual(codes(run([op(success=[200,201])],[op()])),["success_status_removed"])
    def test_header_case(self):self.assertTrue(run([op(p("X-Token",loc="header"))],[op(p("x-token",loc="header"))])["passed"])
    def test_invalid(self):
        for rows in ([op(),op()],[op(success=[True])],[op(p(loc="path"))],[op(p(),p())],[op(method="bad")],[op(path="items")]):
            with self.assertRaises(ValueError):run(rows,[])
