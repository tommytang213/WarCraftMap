import unittest
from jass_order import verify_order, verify_native_expression_budget, move_origin_helpers, ORIGIN_HELPERS, ORIGIN_CALLER


def fn(name, body=b""):
    return b"function " + name + b" takes nothing returns nothing\n" + body + b"\nendfunction\n"


class JassOrder(unittest.TestCase):
    def test_reserved_primitive_name_reproduces_native_lobby_compile_error(self):
        for script in (
            fn(b"EscortMarkerSync", b"    local integer handle = GetHandleId(ship)"),
            b"function Attach takes integer handle returns nothing\nendfunction\n",
            b"globals\n    integer handle\nendglobals\n",
            fn(b"handle"),
        ):
            with self.assertRaisesRegex(ValueError, "reserved JASS declaration name handle"):
                verify_order(script)
        good = fn(b"EscortMarkerSync", b"    local integer shipHandleId = GetHandleId(ship)\n"
                  b"    local handle carrier = null\n"
                  b'    call Display("local integer handle") // local integer handle')
        verify_order(good)

    def test_native_source_rejects_literal_escape_in_code(self):
        for text in [b"call Tick()" + bytes([92]) + b"n    call Monitor()", b"local integer x = 0" + bytes([92]) + b"n    local unit y = null"]:
            with self.assertRaisesRegex(ValueError, "unexpected backslash outside JASS"):
                verify_native_expression_budget(text)
        verify_native_expression_budget(b'call Display("C:' + bytes([92,92]) + b'test") // note ' + bytes([92]) + b"n")

    def test_native_expression_budget_rejects_historical_oversized_chain(self):
        long_chain = b" or ".join([b"GetItemTypeId(GetManipulatedItem()) == 'Z000'"] * 165)
        with self.assertRaisesRegex(ValueError, "source-line budget"):
            verify_native_expression_budget(b"if " + long_chain + b" then")
        short_chain = b" or ".join([b"a"] * 34)
        with self.assertRaisesRegex(ValueError, "logical-expression budget"):
            verify_native_expression_budget(b"if " + short_chain + b" then")
        verify_native_expression_budget(b"if " + b" or ".join([b"a"] * 33) + b" then")
        verify_native_expression_budget(b'call Display("' + b" or " * 50 + b'") // ' + b" and " * 50)

    def test_reject_forward_direct_call_and_callback_reference(self):
        for body in (b"call WC3Poc_Later()", b"call Register(function WC3Poc_Later)"):
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, "precedes definition"):
                verify_order(fn(b"Earlier", body) + fn(b"WC3Poc_Later"))

    def test_native_calls_and_strings_are_not_authored_references(self):
        code = fn(b"WC3Poc_Existing") + fn(b"Main", b'''
        call WC3Poc_Existing()
        call Native(function WC3Poc_Existing)
        call Display("WC3Poc_Missing() // function WC3Poc_Absent")
        call Display("escaped \\" text WC3Poc_Missing()")
        // call WC3Poc_Missing()
        call NativeOther('ABCD')
        ''')
        self.assertEqual(verify_order(code), {"mapFunctionCount":2,"mapReferenceCount":2,"directCallArityChecked":1,"callbackArityChecked":1})

    def test_duplicate_and_undefined_authored_symbols_are_errors(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            verify_order(fn(b"A") + fn(b"A"))
        with self.assertRaisesRegex(ValueError, "unresolved authored"):
            verify_order(fn(b"A", b"call WC3Poc_Missing()"))

    def test_arity_handles_nested_calls_array_index_empty_strings_and_rawcodes(self):
        callee = b"function WC3Poc_Target takes string a, integer b, integer c returns nothing\nendfunction\n"
        good = fn(b"Main", b'call WC3Poc_Target("", Nested(a[Index(1,2)],3), \'ABCD\')')
        self.assertEqual(verify_order(callee+good)["directCallArityChecked"],1)
        for bad in (b'call WC3Poc_Target("text", 1)', b'call WC3Poc_Target("text", 1, 2, 3)',
                    b'call WC3Poc_Target("text", , 3)', b'call WC3Poc_Target("text", 1, )',
                    b'call WC3Poc_Target("text", [1), 3)'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                verify_order(callee+fn(b"Main",bad))
        with self.assertRaisesRegex(ValueError,"code reference takes arguments"):
            verify_order(callee+fn(b"Main",b"call Register(function WC3Poc_Target)"))

    def test_origin_relocation_preserves_exact_functions_and_callers(self):
        site, actor, ready, yard = ORIGIN_HELPERS
        a, b, c = fn(site), fn(actor, b"call "+site+b"()"), fn(ready, b"call "+actor+b"()")
        d = fn(yard, b"call "+actor+b"()")
        handler = fn(b"WC3Poc_DockAction", b"call "+yard+b"()")
        rest=fn(b"Other", b"call "+ready+b"()")
        script=handler+a+b+c+d+rest
        with self.assertRaisesRegex(ValueError, "precedes definition"):
            verify_order(script)
        ordered=move_origin_helpers(script)
        self.assertLess(ordered.index(a), ordered.index(b))
        self.assertLess(ordered.index(b), ordered.index(c))
        self.assertLess(ordered.index(c), ordered.index(d))
        self.assertLess(ordered.index(d), ordered.index(handler))
        for part in (a,b,c,d,handler,rest):
            self.assertEqual(ordered.count(part),1)
        self.assertEqual(verify_order(ordered),{"mapFunctionCount":6,"mapReferenceCount":5,"directCallArityChecked":5,"callbackArityChecked":0})
        with self.assertRaisesRegex(ValueError,"witness changed"):
            move_origin_helpers(ordered)
