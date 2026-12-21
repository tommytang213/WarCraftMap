"""Use inherited 华夏钱庄 authority in the full world build, not a second ledger."""
import re


def single_personal_bank(script, lexicon):
    def label(key):
        return b'"' + lexicon[key].encode("utf-8") + b'"'

    def cut(begin, end, body):
        a = body.index(begin)
        b = body.index(end, a + len(begin))
        return body[:a] + body[b:]

    def function(source, name, transform):
        pattern = rb"(?ms)^function WC3Poc_" + name + rb" takes[^\r\n]+\n(.*?)^endfunction"
        matches = list(re.finditer(pattern, source))
        if len(matches) != 1:
            raise ValueError("expected one original banking integration hook")
        start, end = matches[0].span(1)
        return source[:start] + transform(source[start:end]) + source[end:]

    script = function(script, b"FinanceStatement", lambda body:
        cut(b"    loop\n", b"    if WC3Poc_CommonwealthGoverns", body))
    script = script.replace(label("Original bank balance (negative means debt): "), '"錢莊結餘（負數為欠款）： "'.encode(), 1)
    script = script.replace(label(". Use the original bank for its funds."), '"。"'.encode(), 1)
    script = script.replace(label("No charted harbors, charters or deposited savings yet."), '"尚未有港口記入海圖，亦未持有港務特許。"'.encode(), 1)
    script = function(script, b"CivicBank", lambda body:
        '    call WC3Poc_Say(p, "個人款項由原有錢莊保管。請在錢莊使用原有存款或提款服務。")\n'.encode())
    script = function(script, b"CivicBoard", lambda body: re.sub(
        rb'(?m)^    call WC3Poc_Say\(p, [^\n]*WC3PocCivicSavings[^\n]*\n', b"", body))

    def council_show(body):
        body = cut(b"        elseif view == 1 or view == 2 then\n", b"        elseif view == 3 then\n", body)
        for n, key in ((1, "Deposit into the local bank"), (2, "Withdraw from the local bank")):
            line = b"            call WC3Poc_CouncilMenuAdd(i, %d, " % n + label(key) + b")\n"
            if body.count(line) != 1:
                raise ValueError("expected one redundant civic banking control")
            body = body.replace(line, b"", 1)
        return body

    def council_action(body):
        body = cut(b"    elseif view == 1 or view == 2 then\n", b"    elseif view == 3 then\n", body)
        return cut(b"    elseif action == 1 or action == 2 then\n",
                   b"    elseif action == 3 and WC3Poc_PoliticalTradeOpen", body)

    script = function(script, b"CouncilMenuShow", council_show)
    script = function(script, b"CouncilMenuAction", council_action)
    script = script.replace(b" or WC3PocCivicSavings[key] > 0", b"")
    script = script.replace(b" + " + label(" | savings ") + b" + I2S(WC3PocCivicSavings[key])", b"")
    # Keep the positional audit format for existing developer comparisons, but
    # its old per-port deposit field is permanently zero in this map.
    script = script.replace(b'I2S(WC3PocCivicSavings[i * 32 + n])', b'I2S(0)')
    if b"WC3PocCivicSavings" in script:
        raise ValueError("a second personal savings ledger is still reachable")
    return script
