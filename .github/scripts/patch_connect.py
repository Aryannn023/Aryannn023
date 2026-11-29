"""One-time patch: swap the connect panel's two link cards for four
(GitHub, Instagram, Linktree, CampusConnect) and add the OPEN TO strip.

The character art and the webfont stay untouched, so this only rewrites markup.
"""
import re
import sys

TAIL = '''<g class="rise d3"><a class="link" href="https://github.com/Aryannn023" target="_blank" rel="noopener"><rect x="390" y="170" width="330" height="96" rx="18" fill="#ffffff08" stroke="#ffffff12"/><rect x="390" y="170" width="4" height="96" rx="2" fill="#f472b6" fill-opacity="0.7"/><circle cx="440" cy="204" r="20" fill="#f472b6" fill-opacity="0.12" stroke="#f472b6" stroke-opacity="0.4"/><g transform="translate(431 195)"><g transform="translate(0.00 0.00) scale(0.7500)"><path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12" fill="#f472b6"/></g></g><text class="t" x="474" y="205" font-size="15" font-weight="600" fill="#eef0ff">GitHub</text><text class="m" x="474" y="225" font-size="10" fill="#8b90ab">@Aryannn023</text><text class="m" x="474" y="243" font-size="9.5" fill="#5d6280">repos, commits, half-finished ideas</text></a></g><g class="rise d4"><a class="link" href="https://www.instagram.com/aryan.aws" target="_blank" rel="noopener"><rect x="736" y="170" width="330" height="96" rx="18" fill="#ffffff08" stroke="#ffffff12"/><rect x="736" y="170" width="4" height="96" rx="2" fill="#e1306c" fill-opacity="0.7"/><circle cx="786" cy="204" r="20" fill="#e1306c" fill-opacity="0.12" stroke="#e1306c" stroke-opacity="0.4"/><g transform="translate(777 195)"><g transform="translate(0.00 0.00) scale(0.7500)"><path d="M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077" fill="#e1306c"/></g></g><text class="t" x="820" y="205" font-size="15" font-weight="600" fill="#eef0ff">Instagram</text><text class="m" x="820" y="225" font-size="10" fill="#8b90ab">@aryan.aws</text><text class="m" x="820" y="243" font-size="9.5" fill="#5d6280">builds, reels, behind the scenes</text></a></g><g class="rise d5"><a class="link" href="https://linktr.ee/aryan.aws" target="_blank" rel="noopener"><rect x="390" y="282" width="330" height="96" rx="18" fill="#ffffff08" stroke="#ffffff12"/><rect x="390" y="282" width="4" height="96" rx="2" fill="#43e660" fill-opacity="0.7"/><circle cx="440" cy="316" r="20" fill="#43e660" fill-opacity="0.12" stroke="#43e660" stroke-opacity="0.4"/><g transform="translate(431 307)"><g transform="translate(0.00 0.00) scale(0.7500)"><path d="m13.73635 5.85251 4.00467-4.11665 2.3248 2.3808-4.20064 4.00466h5.9085v3.30473h-5.9365l4.22865 4.10766-2.3248 2.3338L12.0005 12.099l-5.74052 5.76852-2.3248-2.3248 4.22864-4.10766h-5.9375V8.12132h5.9085L3.93417 4.11666l2.3248-2.3808 4.00468 4.11665V0h3.4727zm-3.4727 10.30614h3.4727V24h-3.4727z" fill="#43e660"/></g></g><text class="t" x="474" y="317" font-size="15" font-weight="600" fill="#eef0ff">Linktree</text><text class="m" x="474" y="337" font-size="10" fill="#8b90ab">linktr.ee/aryan.aws</text><text class="m" x="474" y="355" font-size="9.5" fill="#5d6280">every link in one place</text></a></g><g class="rise d6"><a class="link" href="https://github.com/Aryannn023/CampusConnect" target="_blank" rel="noopener"><rect x="736" y="282" width="330" height="96" rx="18" fill="#ffffff08" stroke="#ffffff12"/><rect x="736" y="282" width="4" height="96" rx="2" fill="#22d3ee" fill-opacity="0.7"/><circle cx="786" cy="316" r="20" fill="#22d3ee" fill-opacity="0.12" stroke="#22d3ee" stroke-opacity="0.4"/><g transform="translate(777 307)"><g transform="translate(0.00 0.00) scale(0.7500)"><path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12" fill="#22d3ee"/></g></g><text class="t" x="820" y="317" font-size="15" font-weight="600" fill="#eef0ff">CampusConnect</text><text class="m" x="820" y="337" font-size="10" fill="#8b90ab">college app + AI assistant</text><text class="m" x="820" y="355" font-size="9.5" fill="#5d6280">groups, notices, attendance, marks</text></a></g><g class="rise d6"><rect x="390" y="392" width="676" height="58" rx="16" fill="url(#c-aur)" fill-opacity="0.09" stroke="#ffffff14"/><text class="m" x="414" y="417" font-size="9" letter-spacing="2.2" fill="#22d3ee">OPEN TO</text><text class="t" x="414" y="438" font-size="13.5" fill="#eef0ff">Internships &#160;&#183;&#160; Freelance frontend &#160;&#183;&#160; Collabs on AI tools &#160;&#183;&#160; replies fast, IST</text><g transform="translate(1028 418)"><g class="nudge"><path d="M0 6 H22 M17 1 L23 6 L17 11" fill="none" stroke="#f472b6" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g></g></g>'''


def main():
    s = open("connect.svg", encoding="utf-8").read()

    start = s.index('<g class="rise d3">')
    neon = s.index('<text class="m" x="390" y="400"')
    after = re.sub(r'^<text class="m" x="390" y="400"[^>]*>.*?</text>', "", s[neon:], flags=re.S)

    out = s[:start] + TAIL + after
    out = out.replace('height="420" viewBox="0 0 1120 420"', 'height="470" viewBox="0 0 1120 470"')
    out = out.replace('<rect width="1120" height="420" fill=', '<rect width="1120" height="470" fill=')
    out = out.replace('x="40" y="14" width="278" height="390"',
                      'x="34" y="8" width="320" height="449"')
    out = out.replace('.d4{animation-delay:.55s}',
                      '.d4{animation-delay:.55s}\n.d5{animation-delay:.7s}.d6{animation-delay:.85s}'
                      '\n.link{transition:opacity .2s ease}.link:hover{opacity:.86}')

    checks = [
        ('viewBox 470', 'viewBox="0 0 1120 470"' in out),
        ('instagram', 'https://www.instagram.com/aryan.aws' in out),
        ('linktree', 'https://linktr.ee/aryan.aws' in out),
        ('github', 'https://github.com/Aryannn023' in out),
        ('campus', 'https://github.com/Aryannn023/CampusConnect' in out),
        ('d6 css', '.d6{animation-delay:.85s}' in out),
        ('character resized', 'width="320" height="449"' in out),
        ('neon text dropped', '// the neon sign' not in out),
    ]
    bad = [name for name, ok in checks if not ok]
    if bad:
        print('FAILED:', ', '.join(bad))
        sys.exit(1)

    import xml.dom.minidom
    xml.dom.minidom.parseString(out.encode())
    open("connect.svg", "w", encoding="utf-8").write(out)
    print('ok', len(out.encode()))


if __name__ == "__main__":
    main()
