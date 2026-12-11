import json
p = r'D:\yominelectric-main\reports\geo\_work\visual-check-2026-12-11.json'
d = json.load(open(p, encoding='utf-8'))
for vp, v in d['viewports'].items():
    par = v['parity']; L = v['live']['metrics']; C = v['local']['metrics']
    print(vp.ljust(10),
          'items=', par['sameItemCount'],
          'gridW=', par['sameGridWidth'],
          'statW=', par['sameTargetWidth'],
          'delta=', par['targetWidthDelta'],
          'font=', par['sameFontSize'],
          'overflow live/local=', L['horizontalOverflow'], C['horizontalOverflow'])
    print('   texts live=', par['liveTexts'], ' local=', par['localTexts'])
    print('   grid scroll/client local=', C['grid']['scrollW'], C['grid']['clientW'],
          ' live=', L['grid']['scrollW'], L['grid']['clientW'])
