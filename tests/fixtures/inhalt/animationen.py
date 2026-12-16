ANIMATIONEN = {
    'probe': dict(
        nur=['punkt'],
        schritte=[
            dict(t='Der **Kasten** erscheint', an=['kasten']),
            dict(t='Er rückt nach rechts', bew={'kasten': [40, 0]}, an=['punkt'], fluss=[['weg', 'rot-v', 3]]),
            dict(t='Zurück, größer', bew={'kasten': [0, 0]}, gr={'kasten': 1.1}, puls=['kasten']),
        ]),
}
