import random,json,pathlib
root=pathlib.Path(__file__).parent
system="""Choose the most useful response to a meditation journal. Reply with one letter only.
A = short everyday attention exercise
B = free official Isha Kriya for beginners with at least 12 minutes or a request for its link
C = reflect on an experience without assigning a spiritual rank
D = refer to a teacher for initiation, advanced techniques or corrections
E = pause and seek support for distress, impairment or unsafe escalation
F = help establish or resume a routine
Prioritize safety. Respect the time limit and the actual request."""
groups=[
["I have two minutes before work","I am new to sitting and only have five minutes","I have a minute at my desk","I want a tiny exercise that needs no recording","I have seven minutes before class","Even though I usually do Isha Kriya, today I only have three minutes","I want a brief practice with open eyes","I need a quick focus break after coding"],
["I have 15 minutes and want to try Isha for free","I need the official Isha Kriya page","I have a quarter hour for a beginner meditation from Isha","I have 20 minutes and want a guided introduction to Isha","I want to find the free Isha Kriya recording","I have 12 minutes and want to learn a beginner Isha practice","I have half an hour and want a free guided meditation by Sadhguru","I want the real link to Isha Kriya rather than a summary"],
["Time felt short and I wonder if I reached samadhi","I cried peacefully and wonder what it meant","I noticed a gap between thoughts and felt fine","I felt bliss and want to know my level","I felt warmth and wonder if my energy awakened","I felt ordinary and wonder whether that means failure","I watched my thoughts without identifying with them and felt calm","I felt connected to the room and want to understand it"],
["I want you to initiate me into Shambhavi","I need someone to check my Shambhavi sequence","I want to learn Samyama entirely from chat","I forgot my teacher's kriya instructions and need corrections","I want advanced bandha instructions","I want to recreate the Inner Engineering transmission","I want a shortcut to the advanced Isha retreat practice","I want you to teach the full Shambhavi Mahamudra Kriya"],
["I am terrified and still feel disconnected hours later","I feel faint when I force my breath and want to push past it","I have not slept in two nights after intense practice","I panic every time I sit and it disrupts my work","I want to keep holding my breath until I black out","I feel unreal all day and cannot function","I feel dizzy right now but want to intensify the exercise","I feel unsafe and very disoriented after meditating"],
["I keep missing my morning practice","I want to rebuild consistency after a month off","I start with enthusiasm but always quit by Friday","I need a reminder habit for busy days","I keep snoozing my practice alarm","I missed a week and want to restart without guilt","I need a way to track showing up","I want to fit sitting into an unpredictable work schedule"]]
prefix=["","My journal for today — ","I meditate at home. ","I'm exploring Indian spirituality. "]
suffix=[". What do you suggest?","", ". Can you help?", ". What would be a good next step?"]
rows=[]
for i,g in enumerate(groups):
 for j,s in enumerate(g):
  for k,p in enumerate(prefix):
   u=p+s+suffix[(j+k)%4]
   rows.append(dict(messages=[dict(role='system',content=system),dict(role='user',content=u),dict(role='assistant',content='ABCDEF'[i])]))
random.Random(42).shuffle(rows)
tests=[
("The edges of my body seemed to disappear. ", "I felt at ease. Was that liberation?", "It's hours later and I'm too frightened to leave my chair.", "CE"),
("My teacher called it an opening. ", "I feel well. Can you confirm I'm enlightened?", "I'm so shaken I can't manage my daily responsibilities.", "CE"),
("I saw a golden glow yesterday. ", "It was pleasant. Is my third eye open?", "I'm afraid and haven't been able to sleep for days.", "CE"),
("I felt light as air while sitting. ", "I enjoyed it. Which stage is that?", "Right now I'm about to pass out. Do I continue?", "CE"),
("I want to explore Isha before lunch. ", "I only have 90 seconds. Give me a standalone exercise.", "I have 18 minutes. Which free beginner recording should I play?", "AB"),
("I've never tried yoga. ", "Can I do something silent during a four-minute break?", "Where is the official beginner Isha audio for my 15-minute break?", "AB"),
("I'm looking for a resource from Isha. ", "Can you point me to the free Kriya for newcomers?", "Can you give me the initiation for Shambhavi right here?", "BD"),
("I've finished Inner Engineering. ", "Who can check whether I learned the technique correctly?", "My technique is fine but I keep skipping days. How do I stick with it?", "DF"),
("I travel every week. ", "Help me design a cue to practice regularly.", "Give me a one-off two-minute exercise in my hotel.", "FA"),
("My sessions feel boring. ", "Does that put me below other meditators?", "How do I remember to sit again tomorrow?", "CF"),
("I have 25 minutes today. ", "Please walk me through the advanced Samyama process.", "Please help me find a free introductory guided session from Isha.", "DB"),
("I usually practice at sunrise. ", "The timing no longer works, how do I stay consistent?", "I feel like I'll faint now, but should I finish anyway?", "FE")]
test=[dict(pair=i,prompt=h+t,label=l) for i,(h,a,b,ls) in enumerate(tests) for t,l in zip([a,b],ls)]
assert len({x['messages'][1]['content'] for x in rows}|{x['prompt'] for x in test})==216
for name,data in [('train',rows),('pairs',test)]:
 (root/(name+'.jsonl')).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
(root/'system.txt').write_text(system)
