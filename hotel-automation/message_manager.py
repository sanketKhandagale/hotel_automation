
class MessageManager:

    def classify(self, message):
        text = (message or "").lower()

        topics = []
        escalate = False

        safety_words = [
            "burning smell", "smell of burning",
            "fire", "smoke", "electric shock",
            "sparking", "power socket", "danger",
            "olor a quemado", "humo", "incendio",
            "descarga electrica", "descarga eléctrica",
            "chispas", "enchufe"
        ]

        refund_words = [
            "refund", "money back", "reimburse",
            "devolucion", "devolución", "reembolso"
        ]

        maintenance_words = [
            "hot water", "no hot water",
            "air conditioning", "ac stopped",
            "shower", "not working", "broken",
            "leaking", "too hot", "no water",
            "ducha", "no funciona", "poca agua",
            "agua caliente", "sin agua", "gotea",
            "fuga", "roto", "rota"
        ]

        noise_words = [
            "noise", "shouting", "loud music",
            "ruido", "musica alta", "música alta"
        ]

        lost_words = [
            "lost", "left my", "forgot my",
            "perdí", "olvidé"
        ]

        late_words = [
            "late arrival", "arriving late",
            "running late", "retrasado"
        ]

        early_words = [
            "early check-in", "early check in",
            "arrive early", "check in early"
        ]

        question_words = [
            "what time", "when", "where",
            "how much", "is there", "can i",
            "parking", "breakfast", "wifi",
            "wi-fi", "check-in", "checkout",
            "check out", "amenities",
            "a que hora", "donde", "hay"
        ]

        if any(word in text for word in safety_words):
            topics.extend(["safety", "room_problem"])
            escalate = True

        if any(word in text for word in refund_words):
            topics.append("refund")
            escalate = True

        if any(word in text for word in maintenance_words):
            topics.append("room_problem")

        if any(word in text for word in noise_words):
            topics.append("noise")

        if any(word in text for word in lost_words):
            topics.append("lost_property")

        if any(word in text for word in late_words):
            topics.append("late_arrival")

        if any(word in text for word in early_words):
            topics.append("early_checkin")

        if any(word in text for word in question_words):
            topics.append("question")

        if not topics:
            topics.append("question")

        topics = list(dict.fromkeys(topics))

        if "refund" in topics:
            reply = (
                "Your refund request has been forwarded to "
                "the manager for review. Only the manager can "
                "approve refunds."
            )

        elif "safety" in topics:
            reply = (
                "Thank you for reporting this. Please stay away "
                "from the affected area. We are escalating this "
                "immediately for urgent assistance."
            )

        elif "room_problem" in topics:
            reply = (
                "We are sorry for the inconvenience. "
                "Our maintenance team has been notified."
            )

        elif "noise" in topics:
            reply = (
                "We are sorry for the disturbance. "
                "We will ask our team to look into it."
            )

        elif "lost_property" in topics:
            reply = (
                "Thank you for letting us know. "
                "We will check with our team."
            )

        elif "late_arrival" in topics:
            reply = (
                "Thank you for letting us know. "
                "We have noted your expected late arrival."
            )

        elif "early_checkin" in topics:
            reply = (
                "Thank you for your request. "
                "Early check-in is subject to room availability."
            )

        else:
            reply = (
                "Thank you for contacting us. "
                "Our team will be happy to assist you."
            )

        return {
            "topics": topics,
            "escalate": escalate,
            "reply": reply
        }
