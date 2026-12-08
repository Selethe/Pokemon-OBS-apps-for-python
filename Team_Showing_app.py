import re
import os
import obsws_python as obs

SCRIPT_DIR = os.getcwd()
OBS_HOST = os.getenv("OBS_HOST", "localhost")
OBS_PORT = int(os.getenv("OBS_PORT", "4455"))
OBS_PASSWORD = os.getenv("OBS_PASSWORD")
SCENE_NAME = os.getenv("OBS_SCENE")

## OBS Connection
cl = obs.ReqClient(
                host=OBS_HOST,
                port=OBS_PORT,
                password=OBS_PASSWORD,
                timeout=5
            )

## Team Reader
def parse_stats(line):
    """Parse EVs or IVs into a stat dictionary."""
    stats = {
        'HP': '', 'Atk': '', 'Def': '',
        'SpA': '', 'SpD': '', 'Spe': ''
    }

    for value, stat in re.findall(r'(\d+)\s+([A-Za-z]+)', line):
        stats[stat] = value

    return stats

def url_stat_parse(Vs, Vdict):
    result_string = ''
    for key in Vdict.keys():
        if Vdict[key]:
            result_string = result_string + f'{key.lower()}_{Vs}={Vdict[key]}&'
        
    return result_string
    
def URL_params_maker(pokemon_dict:dict):
    url = '\\Pokemon-stats-ability-moves.html?'
    for key in pokemon_dict.keys():
        if pokemon_dict[key]:
            match key:
                case 'item':
                    url = url + (f'{key}={pokemon_dict[key].lower().replace(' ','-')}&')
                case 'EVs':
                    url = url + url_stat_parse('ev',pokemon_dict[key])
                case 'IVs':
                    url = url + url_stat_parse('iv',pokemon_dict[key])
                case 'moves':
                    url = url + f'{key}={','.join(pokemon_dict[key]).replace(' ','-')}&'
                case _:
                    url = url + f'{key}={pokemon_dict[key]}&'
           
    return url

def parse_pokemon(pokemon):
    details = [line.strip() for line in pokemon.strip().splitlines()]

    result = {
        'nickname': '',
        'pokemon': '',
        'item': '',
        'ability': '',
        'EVs': parse_stats(''),
        'nature': '',
        'IVs': parse_stats(''),
        'Shiny': '',
        'tera': '',
        'moves': []
    }

    # Parse Pokémon name, nickname and held item
    match = re.match(
        r'^(?:(.*?)\s*\(([^()]*)\)\s*|(.*?)\s*)(?:@\s*(.*))?$',
        details[0]
    )

    if match:
        first_with_parens, second, first_without_parens, third = match.groups()
        first = first_with_parens if first_with_parens is not None else first_without_parens

    if second:
        result['nickname'] = first
        result['pokemon'] = second
    else:
        result['pokemon'] = first

    result['item'] = third or ''

    # Parse remaining lines
    for line in details[1:]:
        if line.startswith('Ability:'):
            result['ability'] = line.removeprefix('Ability:').strip()

        elif line.startswith('EVs:'):
            result['EVs'] = parse_stats(line)

        elif line.startswith('IVs:'):
            result['IVs'] = parse_stats(line)

        elif line.endswith('Nature'):
            result['nature'] = line.removesuffix('Nature').strip()

        elif line.startswith('Shiny:'):
            result['Shiny'] = line.removeprefix('Shiny:').strip()

        elif line.startswith('Tera Type:'):
            result['tera'] = line.removeprefix('Tera Type:').strip()

        elif line.startswith('- '):
            result['moves'].append(line[2:].strip())
    result['url'] = URL_params_maker(result)
    return result

with open(str(SCRIPT_DIR)+'\\pokemon_team.txt', encoding='utf-8') as f:
    txt = f.read()

pokemon_dicts = [
    parse_pokemon(pokemon)
    for pokemon in txt.strip().split('\n\n')
    if pokemon.strip()
]
[x['url'] for x in pokemon_dicts]
## str(script_dir)+pokemon_dicts[0]['url']

## Whole Team

## Single pokemon Lighting