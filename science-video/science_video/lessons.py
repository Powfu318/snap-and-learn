"""K–2 topic catalog and English storyboard generation."""




SAMPLES = {
    'Sandpaper': ('Rough', 'it has many tiny grains', '#c59065'),
    'Rough rock': ('Rough', 'it has bumps and pits', '#9d9fa9'),
    'Glass marble': ('Smooth', 'its outside surface is even', '#6ec4e6'),
    'Smooth plastic': ('Smooth', 'its flat face feels even', '#8ed4af'),
}


def build_science_lesson(sample='Sandpaper', answer=''):
    if sample not in SAMPLES or answer not in ('', 'Rough', 'Smooth'):
        raise ValueError('Select a known sample and a valid answer.')
    category, evidence, _ = SAMPLES[sample]
    mode = 'teaching' if not answer else ('verification' if answer == category else 'correction')
    name = sample.lower()
    if mode == 'correction':
        feedback = f'You chose {answer.lower()}. This {name} goes with {category.lower()} samples because {evidence}.'
    elif mode == 'verification':
        feedback = f'Correct! This {name} feels {category.lower()} because {evidence}.'
    else:
        feedback = f'This {name} is {category.lower()} because {evidence}.'

    specs = [
        ('LOOK CLOSELY', 'Let us sort four samples by how their surfaces feel.', 'What do you notice?', 'observe', list(SAMPLES), 5),
        ('COMPARE TWO SURFACES', 'Sandpaper has tiny grains. This glass marble has an even surface.', 'Grainy surface | Even surface', 'compare', ['Sandpaper','Glass marble'], 6),
        ('SORT THE SAMPLES', 'Sandpaper and the bumpy rock are rough. The marble and this plastic are smooth.', 'Rough | Smooth', 'sort', list(SAMPLES), 7),
        ('CHECK YOUR THINKING', f'Where does this {name} belong? Think about its surface.', f'Where does this {name} belong?', 'question', [sample], 6),
        ('LOOK AT THE EVIDENCE', feedback, f'{sample}: {category.lower()}', 'feedback', [sample], 6),
    ]
    scenes = []
    for heading, narration, display_text, action, names, duration in specs:
        scenes.append(dict(heading=heading, narration=narration, speech=narration,
                           compact=narration, on_screen=display_text, kind=action,
                           objects=[dict(name=s, count=1, texture=SAMPLES[s][0]) for s in names],
                           actions=[dict(type=action)], duration=duration))
    return dict(title='Toby Sorts Materials', grade=2, topic='Surface texture',
                standard='2-PS1-1', mode=mode, sample=sample, student_answer=answer or None,
                correct_category=category, scenes=scenes)


TOPIC_ROWS = [
    ('K-PS2-1', 'How far does a ball roll?', 'dog_stadium', 'Use the same ball, floor, and start line for both tests.', 'Same ball + same floor', 'In this model, a gentle push rolls the ball past one mark. A stronger push rolls it past three.', 'Gentle push → 1 mark; Stronger push → 3 marks', 'Which push sent the ball farther in this test?', 'Stronger push', 'Gentle push', 'The stronger push sent the ball past more marks.'),
    ('K-PS2-2', 'Can a guide turn a rolling ball?', 'dog_stadium', 'A ball rolls past the target. We need to change its direction.', 'Ball → Missed target', 'In the model, an angled guide turns the ball toward the target. Compare where it ends each time.', 'No guide → Missed target; Angled guide → Target', 'Which design helped the ball reach the target?', 'Angled guide', 'No guide', 'The guide changed the direction of the ball.'),
    ('K-LS1-1', 'What do animals need?', 'rabbit_forest', 'Watch a rabbit and a bird during the day.', 'Rabbit + Bird', 'Both animals eat food and drink water. Their foods can be different.', 'Rabbit → Food and water; Bird → Food and water', 'What did both animals drink?', 'Water', 'Sunlight', 'Both animals drank water.'),
    ('K-ESS2-1', 'What pattern is in a weather chart?', 'dino_space', 'Record a weather observation at the same time each day.', 'Observe → Record', 'Our example chart has two sunny days and one rainy day.', 'Day 1: Sunny → Day 2: Rainy → Day 3: Sunny', 'Which weather appeared twice?', 'Sunny', 'Rainy', 'Sunny appears on days one and three.'),
    ('K-ESS2-2', 'How can a beaver change a stream?', 'rabbit_forest', 'A beaver piles sticks across a stream.', 'Beaver → Stick dam', 'Water collects behind the dam and can spread into a pond.', 'Before: Stream; After: Pond behind dam', 'What can form behind the dam?', 'Pond', 'Hill', 'The dam slows the water and a pond can form behind it.'),
    ('K-ESS3-1', 'Why does a frog live near a pond?', 'fox_ocean', "Look at a model of a frog's pond habitat.", 'Frog + Pond', 'The pond has water, and insects nearby provide food.', 'Pond → Water; Insects → Food', 'Which place in our model gives the frog water?', 'Pond', 'Dry rock', 'The pond is a source of water in this model.'),
    ('K-ESS3-2', 'How do storm forecasts help?', 'dino_space', 'A forecast says a strong thunderstorm may arrive this afternoon.', 'Forecast → Storm later', 'We can use the forecast to plan ahead with a trusted adult and go indoors before the storm.', 'Weather alert → Make a plan → Go indoors', 'What helps us prepare before a storm?', 'Forecast', "Yesterday's drawing", 'A forecast gives information about weather that may be coming.'),
    ('K-ESS3-3', 'How can we keep litter out of a stream?', 'fox_ocean', 'Wind can blow loose wrappers toward a stream.', 'Loose wrapper → Stream', 'Putting wrappers in a covered bin helps keep them from blowing away.', 'Loose wrapper → Wind; Covered bin → Contained litter', 'Which choice helps keep the stream clean?', 'Covered bin', 'Leave wrappers outside', 'A covered bin holds the wrappers so they are less likely to reach the stream.'),
    ('1-PS4-1', 'What moves when a rubber band makes sound?', 'dino_space', 'Compare a still rubber band with one that is plucked.', 'Still band → Plucked band', 'The plucked band moves back and forth quickly. That motion is a vibration.', 'Still → Quiet; Vibrating → Sound', 'What is the band doing while it makes a sound?', 'Vibrating', 'Staying still', 'The band vibrates back and forth as it makes sound.'),
    ('1-PS4-2', 'Can we see an object without light?', 'dino_space', 'Put a toy in a closed box with a viewing hole.', 'Toy inside box', 'In the model, the toy is hard to see with no light inside. Turn on a lamp and the toy becomes visible.', 'Lamp off → Toy hidden; Lamp on → Toy visible', 'What helps you see the toy?', 'Light', 'A louder sound', 'Light from the lamp reaches the toy and reflects toward your eyes.'),
    ('1-PS4-3', 'Which materials let light pass?', 'dino_space', 'Shine the same flashlight toward clear plastic and cardboard.', 'Flashlight → Swap sample', 'Light passes through the clear plastic. The cardboard blocks most of the light and makes a shadow.', 'Clear plastic → Light passes; Cardboard → Shadow', 'Which sample lets more light through?', 'Clear plastic', 'Cardboard', 'More light passes through the clear plastic in this test.'),
    ('1-PS4-4', 'Can a flashlight send a message?', 'dino_space', 'Two friends agree that two flashes mean hello.', '2 flashes → Hello', 'One friend sends two flashes to the other. They both use the same rule to read the message.', 'Flash → Flash → Hello', 'What does two flashes mean in this code?', 'Hello', 'Goodbye', 'The friends chose hello as the meaning of two flashes.'),
    ('1-LS1-1', 'What can we design by copying a duck foot?', 'fox_ocean', 'A duck has webbing between its toes. The wide foot pushes against water.', 'Duck foot → Wide webbing', 'Use the shape as an idea for a wide swimming fin, then compare it with a narrow model.', 'Webbed foot → Wide fin sketch', "Which design copies the duck's wide foot?", 'Wide fin', 'Narrow stick', 'The wide fin takes its idea from the shape of the webbed foot.'),
    ('1-LS1-2', 'How does a parent bird respond to a chick?', 'rabbit_forest', 'In this example, a chick opens its beak and calls.', 'Chick → Call', 'The adult bird brings food to the nest and feeds the chick.', 'Chick calls → Adult brings food', 'How did the adult respond in this example?', 'Brought food', 'Flew away with the nest', 'The adult brought food after the chick called.'),
    ('1-LS3-1', 'How are a young duck and an adult duck alike?', 'fox_ocean', 'Compare an adult duck and a young duck.', 'Adult duck + Duckling', 'Both have a bill and webbed feet. The duckling is smaller and has fluffier feathers.', 'Same: Bills and webbed feet; Different: Size and feathers', 'What do both ducks have?', 'Webbed feet', 'The same size', 'Both have webbed feet, even though they differ in size.'),
    ('1-ESS1-1', 'What pattern does the Sun follow across the sky?', 'dino_space', 'Look at a drawing of the same sky in morning, midday, and evening.', 'Morning → Midday → Evening', 'The Sun appears low in the east, higher later, and low in the west before sunset.', 'East → Higher sky → West', 'Where does the Sun appear before sunset?', 'Low in the west', 'Low in the east', 'The Sun appears low in the west before sunset.'),
    ('1-ESS1-2', 'Which season has more daylight in Chicago?', 'dino_space', 'Compare daylight on example days in summer and winter in Chicago.', 'Chicago: Summer vs winter', 'The summer example has a longer time between sunrise and sunset.', 'Summer → Longer daylight; Winter → Shorter daylight', 'Which example has more daylight?', 'Summer', 'Winter', 'The summer day shown has more time between sunrise and sunset.'),
    ('2-PS1-1', 'How can we sort rough and smooth samples?', 'dino_space', 'Compare sandpaper, a bumpy rock, a glass marble, and a smooth plastic tile.', 'Sandpaper + Rock + Marble + Plastic', 'Feel or observe the sample surfaces. This sandpaper and rock are rough. This marble and tile are smooth.', 'Rough: Sandpaper and rock; Smooth: Marble and tile', 'Where does the sandpaper belong?', 'Rough', 'Smooth', 'The sandpaper has tiny grains that make its surface rough.'),
    ('2-PS1-2', 'Which material is useful for wiping up water?', 'rabbit_forest', 'Test equal drops of water on a paper towel and a plastic sheet.', 'Same water → Two samples', 'In this example, the towel soaks up water, while water stays in drops on the plastic.', 'Paper towel → Soaks in; Plastic sheet → Drops stay', 'Which tested sample soaked up the water?', 'Paper towel', 'Plastic sheet', 'The water entered the towel, so it is useful for wiping up this spill.'),
    ('2-PS1-3', 'What can the same blocks build?', 'dog_stadium', 'Start with four loose blocks.', '4 loose blocks', 'Join the four blocks into a tower. Take it apart and use all four blocks to make a row.', '4 blocks → Tower → Row of 4', 'How many blocks are in the row?', 'Four', 'Two', 'The same four blocks were used again.'),
    ('2-PS1-4', 'Can melted ice become solid again?', 'dino_space', 'Warm an ice cube until it melts into liquid water.', 'Ice → Liquid water', 'Put the water in a freezer. It freezes and becomes solid ice again.', 'Ice → Water → Ice', 'Which process turns liquid water back into ice?', 'Freezing', 'Warming', 'Cooling the water enough makes it freeze. Melting ice can be reversed.'),
    ('2-LS2-1', 'Does a bean seedling need water?', 'rabbit_forest', 'Start with two similar bean seedlings. Keep light and soil the same.', 'Same light + Same soil', 'In this example, only one plant gets water. Days later, compare how the two plants look.', 'Watered → Stays firm; No water → Wilts', 'What did we change between the two pots?', 'Water', 'Light', 'The two pots got the same light. The amount of water was different.'),
    ('2-LS2-2', 'How can pollen travel between flowers?', 'rabbit_forest', 'Use a soft brush as a model for a pollinator.', 'Brush + Two flowers', 'Touch pollen on one flower, then touch the brush to another flower. Some pollen transfers.', 'Flower 1 → Brush → Flower 2', 'What carried pollen in this model?', 'Brush', 'Flower pot', 'The brush picks up pollen and transfers some to the next flower.'),
    ('2-LS4-1', 'What lives in two different habitats?', 'fox_ocean', 'Compare example observations from a pond and a forest.', 'Pond + Forest', 'Our pond list includes frogs and duckweed. The forest list includes squirrels and oak trees.', 'Pond: Frog and duckweed; Forest: Squirrel and oak', 'Which living thing was on the pond list?', 'Duckweed', 'Oak tree', 'Duckweed was recorded in the pond. These lists are examples, not every species.'),
    ('2-ESS1-1', 'Can land change quickly and slowly?', 'dino_space', 'Compare two examples of changes to land.', 'Two kinds of change', 'A landslide can move soil quickly. A river can wear rock away slowly over many years.', 'Landslide → Quick change; River wearing rock → Slow change', 'Which example can move soil quickly?', 'Landslide', 'River wearing rock over years', 'A landslide can move soil down a slope in a short time.'),
    ('2-ESS2-1', 'Can a cover slow soil washing away?', 'rabbit_forest', 'Pour equal water over similar trays of soil, with different covers.', 'Same slope + Same water', 'In this example, a grass cover slows soil loss more than a cover of a few stones.', 'Grass cover → Less soil lost; Few stones → More soil lost', 'Which cover lost less soil in this example?', 'Grass cover', 'Few stones', 'The grass-covered tray lost less soil in this test.'),
    ('2-ESS2-2', 'How does a map show land and water?', 'fox_ocean', 'Look down on a model with an island surrounded by water.', 'Top view: Island and water', 'On this map, green shows land. Blue shows the water around it.', 'Map key: Green = Land; Blue = Water', 'What does blue show on this map?', 'Water', 'Land', 'The map key tells us that blue stands for water.'),
    ('2-ESS2-3', "Where is Earth's water found?", 'fox_ocean', 'Look for water in examples from Earth.', 'Ocean + River + Glacier', 'Water in the ocean and rivers is liquid. A glacier contains solid water called ice.', 'River → Liquid water; Glacier → Solid ice', 'Where is water shown as solid ice?', 'Glacier', 'River', 'A glacier is made of solid ice.'),
    ('K-2-ETS1-1', 'What problem should our bridge solve?', 'dog_stadium', 'A toy needs to cross a gap without falling in.', 'Toy → Gap → Other side', 'Before building, say what success means. The bridge must span the gap and hold up the toy.', 'Success: Reaches both sides + Holds toy', 'What must this bridge hold?', 'Toy', 'A whole car', 'The design needs to hold the toy in this challenge.'),
    ('K-2-ETS1-2', 'How can a sketch show a bridge idea?', 'dog_stadium', 'Sketch a bridge deck and a support on each side of the gap.', 'Support + Deck + Support', 'Label where the toy goes and what holds the deck above the gap.', 'Toy → Deck; Supports → Hold up deck', 'What holds the deck up in the sketch?', 'Supports', 'Toy', 'The supports hold the deck above the gap.'),
    ('K-2-ETS1-3', 'Which bridge held more blocks?', 'dog_stadium', 'Test two paper bridges across the same gap. Add the same kind of block, one at a time.', 'Same gap + Same blocks', 'In our example, flat paper holds one block. Folded paper holds three.', 'Flat → 1 block; Folded → 3 blocks', 'Which bridge held more blocks in this test?', 'Folded paper', 'Flat paper', 'Folded paper held more blocks in the example test.'),
]


TOPICS = {
    row[0]: dict(zip(
        ('title', 'theme', 'setup', 'setup_visual', 'observe', 'observe_visual',
         'question', 'correct', 'distractor', 'explain'), row[1:]))
    for row in TOPIC_ROWS
}


def visual_steps(text):
    """Convert author-supplied diagram labels into ordered cards and links."""
    cards, links = [], []
    for group in text.split(';'):
        steps = [step.strip() for step in group.split('→')]
        if not steps or not all(steps):
            raise ValueError('Empty diagram step.')
        first = len(cards)
        cards.extend(steps)
        links.extend((i, i + 1) for i in range(first, len(cards) - 1))
    return cards, links


def build_topic(standard, response='Teaching', focus='Sandpaper'):
    topic = TOPICS[standard]
    if response not in ('Teaching', 'Correct answer', 'Incorrect answer'):
        raise ValueError('Unknown response mode.')
    submitted = {'Teaching': '', 'Correct answer': topic['correct'],
                 'Incorrect answer': topic['distractor']}[response]
    if standard == '2-PS1-1':
        texture_answer = {'Teaching': '', 'Correct answer': SAMPLES[focus][0],
                          'Incorrect answer': 'Smooth' if SAMPLES[focus][0] == 'Rough' else 'Rough'}[response]
        return build_science_lesson(focus, texture_answer)

    feedback = topic['explain']
    if response == 'Correct answer':
        feedback = 'Correct! ' + feedback
    if response == 'Incorrect answer':
        feedback = f"You chose {submitted}. Look at the evidence. " + feedback

    # Duration weights are adapted to the recorded narration during encoding.
    specs = [
        ('QUESTION', 'Let us investigate. ' + topic['title'], topic['title'], 'introduce', 4, ''),
        ('SET UP', topic['setup'], 'Set up the investigation', 'reveal', 5, topic['setup_visual']),
        ('OBSERVE', topic['observe'], 'Watch what happens', 'sequence', 8, topic['observe_visual']),
        ('YOUR TURN', topic['question'], topic['question'], 'choose', 6,
         f"{topic['correct']}; {topic['distractor']}" if sum(map(ord, standard)) % 2 else
         f"{topic['distractor']}; {topic['correct']}"),
        ('CHECK THE EVIDENCE', feedback, f"Answer: {topic['correct']}", 'explain', 7, topic['observe_visual']),
    ]
    scenes = []
    for heading, speech, screen, action, seconds, diagram in specs:
        cards, links = visual_steps(diagram) if diagram else ([], [])
        if len(cards) > 4:
            raise ValueError(f'{standard} has too many diagram cards in one scene.')
        scenes.append(dict(heading=heading, kind='diagram', diagram_action=action,
                           narration=speech, speech=speech, compact=speech, duration=seconds,
                           on_screen=screen, objects=[dict(name=card, count=1, kind='diagram_card')
                                                       for card in cards],
                           actions=[dict(type=action, links=links)]))
    modes = {'Teaching': 'teaching', 'Correct answer': 'verification', 'Incorrect answer': 'correction'}
    return dict(title=topic['title'], standard=standard, grade=standard.split('-')[0] if
                not standard.startswith('K-2-') else 'K-2', mode=modes[response],
                student_answer=submitted or None, correct_answer=topic['correct'], scenes=scenes)


def select_codes(scope, standard):
    if scope == 'One lesson':
        return [standard]
    if scope == 'All lessons':
        return list(TOPICS)
    prefixes = {'Kindergarten': ('K-',), 'Grade 1': ('1-',), 'Grade 2': ('2-',),
                'K-2 Engineering': ('K-2-',)}
    return [code for code in TOPICS if code.startswith(prefixes[scope]) and
            not (scope == 'Kindergarten' and code.startswith('K-2-'))]
