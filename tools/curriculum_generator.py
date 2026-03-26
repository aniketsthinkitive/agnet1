"""3-week PT-BR curriculum generator."""

import json
from pathlib import Path
from datetime import datetime, timedelta


def generate_curriculum(output_dir: Path, departure_date: str) -> str:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    dep_date = datetime.strptime(departure_date, "%Y-%m-%d")
    study_start = dep_date - timedelta(days=13)

    week1 = {
        "week": 1,
        "mode": "Vocabulary + Flashcard Drill",
        "start_date": study_start.strftime("%Y-%m-%d"),
        "end_date": (study_start + timedelta(days=6)).strftime("%Y-%m-%d"),
        "daily_duration": "1 hour",
        "categories": [
            {"name": "Greetings", "phrases": [
                {"pt": "Bom dia", "en": "Good morning"},
                {"pt": "Boa tarde", "en": "Good afternoon"},
                {"pt": "Boa noite", "en": "Good evening"},
                {"pt": "Como vai?", "en": "How are you?"},
                {"pt": "Tudo bem, obrigado", "en": "All good, thank you"},
            ]},
            {"name": "Field Vocabulary", "phrases": [
                {"pt": "mangue", "en": "mangrove"},
                {"pt": "folha", "en": "leaf"},
                {"pt": "raiz", "en": "root"},
                {"pt": "espécime", "en": "specimen"},
                {"pt": "floresta", "en": "forest"},
                {"pt": "ilha", "en": "island"},
            ]},
            {"name": "Numbers and Directions", "phrases": [
                {"pt": "um, dois, três, quatro, cinco", "en": "1, 2, 3, 4, 5"},
                {"pt": "esquerda", "en": "left"},
                {"pt": "direita", "en": "right"},
                {"pt": "em frente", "en": "straight ahead"},
            ]},
            {"name": "Courtesy Phrases", "phrases": [
                {"pt": "Por favor", "en": "Please"},
                {"pt": "Obrigado", "en": "Thank you (male speaker)"},
                {"pt": "Com licença", "en": "Excuse me"},
                {"pt": "Desculpe", "en": "Sorry"},
                {"pt": "Muito prazer", "en": "Nice to meet you"},
            ]}
        ]
    }

    week2 = {
        "week": 2,
        "mode": "Conversation Practice + Cultural Context",
        "start_date": (study_start + timedelta(days=7)).strftime("%Y-%m-%d"),
        "end_date": (dep_date - timedelta(days=1)).strftime("%Y-%m-%d"),
        "daily_duration": "1 hour",
        "categories": [
            {"name": "Field Scenarios", "phrases": [
                {"pt": "Onde fica a Enseada do Sueste?", "en": "Where is Enseada do Sueste?"},
                {"pt": "Posso coletar amostras aqui?", "en": "Can I collect samples here?"},
                {"pt": "Preciso de autorização?", "en": "Do I need authorization?"},
            ]},
            {"name": "Collaborator Register", "phrases": [
                {"pt": "Estou ansioso para trabalhar com você", "en": "I'm looking forward to working with you"},
                {"pt": "Podemos combinar os detalhes?", "en": "Can we arrange the details?"},
                {"pt": "Obrigado pela ajuda", "en": "Thank you for your help"},
            ]},
            {"name": "Pousada Interactions", "phrases": [
                {"pt": "Gostaria de reservar um quarto", "en": "I'd like to book a room"},
                {"pt": "Qual o preço por noite?", "en": "What's the price per night?"},
                {"pt": "O café da manhã está incluído?", "en": "Is breakfast included?"},
            ]},
            {"name": "Market Vocabulary", "phrases": [
                {"pt": "Quanto custa?", "en": "How much does it cost?"},
                {"pt": "Tem troco?", "en": "Do you have change?"},
                {"pt": "Uma garrafa de água, por favor", "en": "A bottle of water, please"},
            ]}
        ]
    }

    week3 = {
        "week": 3,
        "mode": "Live Field Practice",
        "start_date": dep_date.strftime("%Y-%m-%d"),
        "end_date": (dep_date + timedelta(days=6)).strftime("%Y-%m-%d"),
        "daily_duration": "1 hour (real interactions)",
        "categories": [
            {"name": "Pousada Interactions", "phrases": [
                {"pt": "Bom dia! O café está pronto?", "en": "Good morning! Is breakfast ready?"},
                {"pt": "Obrigado pela hospitalidade", "en": "Thank you for the hospitality"},
                {"pt": "Posso receber visitas?", "en": "Can I receive visitors?"},
            ]},
            {"name": "Market and Commerce", "phrases": [
                {"pt": "Dois quilos, por favor", "en": "Two kilos, please"},
                {"pt": "Aceita cartão?", "en": "Do you accept card?"},
            ]},
            {"name": "Collaborator Social", "phrases": [
                {"pt": "Vamos tomar um café depois?", "en": "Shall we grab a coffee later?"},
                {"pt": "O trabalho de campo foi ótimo hoje", "en": "Fieldwork was great today"},
            ]},
            {"name": "Emergency Phrases", "phrases": [
                {"pt": "Preciso de ajuda", "en": "I need help"},
                {"pt": "Onde fica o hospital?", "en": "Where is the hospital?"},
                {"pt": "Ligue para emergência", "en": "Call emergency services"},
            ]}
        ]
    }

    camila_phrases = {
        "category": "Romantic Expressions — Cultural Context",
        "note": "Delivered without editorial comment. Charles's effort exceeds his stated goal.",
        "phrases": [
            {"pt": "Você tem sido uma presença muito importante para mim", "en": "You have been a very important presence in my life"},
            {"pt": "Sinto saudade das nossas conversas", "en": "I miss our conversations"},
            {"pt": "Obrigado por tudo que você faz", "en": "Thank you for everything you do"},
            {"pt": "Estar perto de você faz tudo valer a pena", "en": "Being close to you makes everything worth it"},
        ]
    }

    (output_dir / "week1_vocabulary.json").write_text(json.dumps(week1, indent=2, ensure_ascii=False))
    (output_dir / "week2_conversation.json").write_text(json.dumps(week2, indent=2, ensure_ascii=False))
    (output_dir / "week3_field_cards.json").write_text(json.dumps(week3, indent=2, ensure_ascii=False))
    (output_dir / "camila_phrases.json").write_text(json.dumps(camila_phrases, indent=2, ensure_ascii=False))

    return f"Curriculum created at {output_dir} — 3 weeks, study starts {study_start.strftime('%Y-%m-%d')}, departure {departure_date}"
