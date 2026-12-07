
import re
from collections import Counter

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class SignalMeshDetector:

    def __init__(
        self,
        similarity_threshold: float = 0.45,
        time_window_minutes: int = 20,
        minimum_tickets: int = 3
    ):
        self.similarity_threshold = similarity_threshold
        self.time_window_minutes = time_window_minutes
        self.minimum_tickets = minimum_tickets




        self.stop_words = {
            "the", "is", "was", "were", "a", "an", "and",
            "or", "but", "to", "of", "in", "on", "at",
            "for", "my", "me", "i", "we", "our", "it",
            "this", "that", "has", "have", "had", "been",
            "be", "not", "with", "from", "by", "they",
            "their", "them", "he", "she", "you", "your",
            "please", "help", "after", "before", "as",
            "about", "can", "could", "would", "should",
            "company", "product", "purchased"
        }

    # -----------------------------------------
    # 1. DUPLICATE-AWARE COMPLAINT COUNTING
    # -----------------------------------------

    def get_unique_complaints(self, tickets):

        seen_complaints = set()
        unique_complaints = []
        duplicate_count = 0

        for ticket in tickets:

            normalized_message = " ".join(
                ticket.customer_message.lower().split()
            )

            customer = (
                ticket.customer_id
                or str(ticket.ticket_id)
            )

            complaint_key = (
                customer,
                normalized_message
            )

            if complaint_key in seen_complaints:
                duplicate_count += 1
            else:
                seen_complaints.add(complaint_key)
                unique_complaints.append(ticket)

        return unique_complaints, duplicate_count

    # -----------------------------------------
    # 2. IDENTIFY TICKET BUSINESS DOMAIN
    # -----------------------------------------

    def get_ticket_domain(self, ticket):

        message = ticket.customer_message.lower()

        payment_signals = [
            "payment", "paid", "deducted",
            "debited", "charged", "transaction",
            "money", "amount"
        ]

        order_signals = [
            "order", "purchase", "product",
            "delivery", "shipment", "confirmation"
        ]

        security_signals = [
            "hacked", "unauthorized", "compromised",
            "stolen", "fraud", "password"
        ]

        if any(
            word in message
            for word in security_signals
        ):
            return "security"

        has_payment = any(
            word in message
            for word in payment_signals
        )

        has_order = any(
            word in message
            for word in order_signals
        )

        if has_payment and has_order:
            return "payment_order"

        if has_payment:
            return "payment"

        if has_order:
            return "order"

        return ticket.category

    # -----------------------------------------
    # 3. DYNAMIC INCIDENT SEVERITY CALCULATION
    # -----------------------------------------

    def calculate_incident_severity(
        self,
        unique_complaint_count,
        unique_customer_count
    ):

        if (
            unique_complaint_count >= 10
            and unique_customer_count >= 8
        ):
            return "critical"

        elif (
            unique_complaint_count >= 3
            and unique_customer_count >= 3
        ):
            return "high"

        elif (
            unique_complaint_count >= 2
            and unique_customer_count >= 2
        ):
            return "medium"

        else:
            return "low"

    # -----------------------------------------
    # 4. SEMANTIC CLUSTERING WITH DOMAIN FILTER
    # -----------------------------------------

    def build_semantic_clusters(
        self, tickets, similar_pairs, duplicate_pairs
    ):

        parent = list(range(len(tickets)))

        def find(x):

            if parent[x] != x:
                parent[x] = find(parent[x])

            return parent[x]

        def union(x, y):

            root_x = find(x)
            root_y = find(y)

            if root_x != root_y:
                parent[root_y] = root_x

        ticket_index = {
            str(ticket.ticket_id): index
            for index, ticket in enumerate(tickets)
        }

        all_pairs = similar_pairs + duplicate_pairs

        accepted_pairs = []
        rejected_pairs = []

        for pair in all_pairs:

            first_id = pair["ticket_1"]
            second_id = pair["ticket_2"]

            first_index = ticket_index[first_id]
            second_index = ticket_index[second_id]

            first_ticket = tickets[first_index]
            second_ticket = tickets[second_index]

            first_domain = self.get_ticket_domain(
                first_ticket
            )

            second_domain = self.get_ticket_domain(
                second_ticket
            )

            message_1 = " ".join(
                first_ticket.customer_message.lower().split()
            )

            message_2 = " ".join(
                second_ticket.customer_message.lower().split()
            )

            is_duplicate = (
                message_1 == message_2
            )

            if (
                is_duplicate
                or first_domain == second_domain
            ):

                union(first_index, second_index)
                accepted_pairs.append(pair)

            else:

                rejected_pairs.append({
                    **pair,
                    "reason": "Different business domains",
                    "ticket_1_domain": first_domain,
                    "ticket_2_domain": second_domain
                })

        groups = {}

        for index, ticket in enumerate(tickets):

            root = find(index)

            groups.setdefault(root, []).append(ticket)

        clusters = []

        for group in groups.values():

            if len(group) < 2:
                continue

            unique_complaints, duplicate_count = (
                self.get_unique_complaints(group)
            )

            clusters.append({
                "cluster_size": len(group),

                "unique_complaint_count": len(
                    unique_complaints
                ),

                "duplicate_ticket_count": duplicate_count,

                "unique_customer_count": len({
                    ticket.customer_id or str(ticket.ticket_id)
                    for ticket in group
                }),

                "ticket_ids": [
                    str(ticket.ticket_id)
                    for ticket in group
                ],

                "categories": sorted({
                    ticket.category for ticket in group
                }),

                "business_domains": sorted({
                    self.get_ticket_domain(ticket)
                    for ticket in group
                })
            })

        return {
            "clusters": clusters,
            "accepted_pairs": accepted_pairs,
            "rejected_pairs": rejected_pairs
        }

    # -----------------------------------------
    # 5. COMMON KEYWORD EXTRACTION
    # -----------------------------------------

    def extract_common_keywords(self, tickets):

        word_counts = Counter()

        for ticket in tickets:

            words = re.findall(
                r"[a-zA-Z]{3,}",
                ticket.customer_message.lower()
            )

            filtered_words = [
                word for word in words
                if word not in self.stop_words
            ]

            word_counts.update(set(filtered_words))

        common_keywords = [
            {
                "keyword": word,
                "ticket_frequency": count
            }
            for word, count in word_counts.most_common(8)
            if count >= 2
        ]

        return common_keywords

    # -----------------------------------------
    # 6. CATEGORY DISTRIBUTION
    # -----------------------------------------

    def analyze_category_distribution(self, tickets):

        distribution = Counter(
            ticket.category for ticket in tickets
        )

        return [
            {
                "category": category,
                "ticket_count": count
            }
            for category, count in distribution.most_common()
        ]

    # -----------------------------------------
    # 7. RECOMMENDED ACTIONS
    # -----------------------------------------

    def generate_recommendations(
        self, tickets, common_keywords
    ):

        all_messages = " ".join(
            ticket.customer_message.lower()
            for ticket in tickets
        )

        recommendations = []

        payment_signals = [
            "payment", "paid", "deducted",
            "debited", "charged", "transaction"
        ]

        order_signals = [
            "order", "purchase", "product",
            "confirmation", "delivery"
        ]

        if any(
            word in all_messages
            for word in payment_signals
        ):
            recommendations.append(
                "Verify payment gateway and transaction status "
                "for the affected customers."
            )

        if any(
            word in all_messages
            for word in order_signals
        ):
            recommendations.append(
                "Check order creation, confirmation, and "
                "fulfilment records."
            )

        recommendations.append(
            "Compare timestamps and transaction references "
            "to identify a possible shared failure."
        )

        recommendations.append(
            "Escalate the suspected pattern to the support "
            "supervisor for human investigation."
        )

        recommendations.append(
            "Monitor incoming tickets for additional complaints "
            "with similar symptoms."
        )

        return recommendations

    # -----------------------------------------
    # 8. INCIDENT INTELLIGENCE REPORT
    # -----------------------------------------

    def generate_incident_report(
        self, cluster, tickets, incident_alerts
    ):

        ticket_ids = set(cluster["ticket_ids"])

        cluster_tickets = [
            ticket for ticket in tickets
            if str(ticket.ticket_id) in ticket_ids
        ]

        if not cluster_tickets:
            return None

        sorted_tickets = sorted(
            cluster_tickets,
            key=lambda ticket: ticket.created_at
        )

        unique_customers = {
            ticket.customer_id or str(ticket.ticket_id)
            for ticket in cluster_tickets
        }

        unique_complaints, duplicate_count = (
            self.get_unique_complaints(cluster_tickets)
        )

        common_keywords = self.extract_common_keywords(
            cluster_tickets
        )

        category_distribution = (
            self.analyze_category_distribution(cluster_tickets)
        )

        recommendations = self.generate_recommendations(
            cluster_tickets,
            common_keywords
        )

        matching_alert = next(
            (
                alert for alert in incident_alerts
                if set(alert["ticket_ids"]).issubset(ticket_ids)
            ),
            None
        )

        # Calculate severity for every cluster.
        calculated_severity = self.calculate_incident_severity(
            len(unique_complaints),
            len(unique_customers)
        )

        if common_keywords:

            common_theme = ", ".join(
                item["keyword"]
                for item in common_keywords[:3]
            )

        else:

            common_theme = (
                "Related customer complaints requiring review"
            )

        evidence = [
            {
                "ticket_id": str(ticket.ticket_id),
                "customer_id": ticket.customer_id,
                "message": ticket.customer_message,
                "created_at": ticket.created_at.isoformat()
            }
            for ticket in cluster_tickets
        ]

        return {
            "incident_summary": {
                "common_theme": common_theme,
                "total_related_tickets": len(cluster_tickets),
                "unique_complaint_count": len(unique_complaints),
                "duplicate_ticket_count": duplicate_count,
                "affected_customers": len(unique_customers),

                "severity": (
                    matching_alert["severity"]
                    if matching_alert
                    else calculated_severity
                ),

                "incident_status": "suspected"
            },

            "timeline": {
                "first_reported_at": (
                    sorted_tickets[0].created_at.isoformat()
                ),

                "latest_reported_at": (
                    sorted_tickets[-1].created_at.isoformat()
                )
            },

            "common_keywords": common_keywords,

            "category_distribution": category_distribution,

            "evidence": evidence,

            "recommended_actions": recommendations,

            "human_review_required": True
        }

    # -----------------------------------------
    # 9. MAIN INCIDENT DETECTION ENGINE
    # -----------------------------------------

    def detect_incidents(self, tickets):

        similar_pairs = []
        duplicate_pairs = []
        incident_alerts = []

        # Semantic similarity detection
        if len(tickets) >= 2:

            messages = [
                ticket.customer_message
                for ticket in tickets
            ]

            vectorizer = TfidfVectorizer(
                stop_words="english",
                ngram_range=(1, 2),
                max_features=10000
            )

            try:
                embeddings = vectorizer.fit_transform(messages)
                similarity_matrix = cosine_similarity(embeddings)
            except ValueError:
                similarity_matrix = [
                    [0.0 for _ in messages]
                    for _ in messages
                ]

            for i in range(len(tickets)):

                for j in range(i + 1, len(tickets)):

                    score = float(similarity_matrix[i][j])

                    message_1 = " ".join(
                        tickets[i].customer_message.lower().split()
                    )

                    message_2 = " ".join(
                        tickets[j].customer_message.lower().split()
                    )

                    pair = {
                        "ticket_1": str(tickets[i].ticket_id),
                        "ticket_2": str(tickets[j].ticket_id),
                        "similarity_score": round(score, 4)
                    }

                    if message_1 == message_2:

                        duplicate_pairs.append(pair)

                    elif score >= self.similarity_threshold:

                        similar_pairs.append(pair)

        # -----------------------------------------
        # Domain-filtered semantic clusters
        # -----------------------------------------

        semantic_cluster_results = (
            self.build_semantic_clusters(
                tickets,
                similar_pairs,
                duplicate_pairs
            )
        )

        semantic_clusters = (
            semantic_cluster_results["clusters"]
        )

        accepted_pairs = (
            semantic_cluster_results["accepted_pairs"]
        )

        rejected_pairs = (
            semantic_cluster_results["rejected_pairs"]
        )

        # -----------------------------------------
        # Payment and order failure detection
        # -----------------------------------------

        payment_keywords = {
            "payment", "paid", "deducted", "debited",
            "debit", "charged", "transaction", "amount"
        }

        order_failure_keywords = {
            "failed", "failure", "confirmation",
            "confirmed", "not received", "not confirmed",
            "did not receive", "never received", "never got",
            "unsuccessful", "missing order", "order failed",
            "purchase not received"
        }

        matching_tickets = []

        for ticket in tickets:

            message = ticket.customer_message.lower()

            has_payment_signal = any(
                word in message
                for word in payment_keywords
            )

            has_order_failure_signal = any(
                phrase in message
                for phrase in order_failure_keywords
            )

            ticket_domain = self.get_ticket_domain(ticket)

            if (
                has_payment_signal
                and has_order_failure_signal
                and ticket_domain == "payment_order"
            ):

                matching_tickets.append(ticket)

        matching_tickets.sort(
            key=lambda ticket: ticket.created_at
        )

        # -----------------------------------------
        # Time-window burst detection
        # -----------------------------------------

        for i in range(len(matching_tickets)):

            window_tickets = []

            for ticket in matching_tickets[i:]:

                difference = (
                    ticket.created_at
                    - matching_tickets[i].created_at
                )

                if difference.total_seconds() <= (
                    self.time_window_minutes * 60
                ):

                    window_tickets.append(ticket)

                else:
                    break

            unique_customers = {
                ticket.customer_id or str(ticket.ticket_id)
                for ticket in window_tickets
            }

            unique_complaints, duplicate_count = (
                self.get_unique_complaints(window_tickets)
            )

            if len(unique_complaints) >= self.minimum_tickets:

                # Calculate severity dynamically.
                severity = self.calculate_incident_severity(
                    len(unique_complaints),
                    len(unique_customers)
                )

                incident_alerts.append({

                    "incident_type": "payment_order_failure",

                    "severity": severity,

                    "ticket_count": len(window_tickets),

                    "unique_complaint_count": len(
                        unique_complaints
                    ),

                    "duplicate_ticket_count": duplicate_count,

                    "unique_customer_count": len(unique_customers),

                    "time_window_minutes": (
                        self.time_window_minutes
                    ),

                    "ticket_ids": [
                        str(ticket.ticket_id)
                        for ticket in window_tickets
                    ],

                    "alert": (
                        "Possible shared payment and order failure "
                        "incident detected. Human investigation required."
                    )
                })

                break

        # -----------------------------------------
        # Generate incident intelligence reports
        # -----------------------------------------

        incident_reports = []

        for cluster in semantic_clusters:

            report = self.generate_incident_report(
                cluster,
                tickets,
                incident_alerts
            )

            if report:
                incident_reports.append(report)

        # -----------------------------------------
        # Return complete SignalMesh results
        # -----------------------------------------

        return {
            "total_tickets_analyzed": len(tickets),

            "similarity_threshold": self.similarity_threshold,

            "similar_ticket_pairs": similar_pairs,

            "duplicate_ticket_pairs": duplicate_pairs,

            "semantic_clusters": semantic_clusters,

            "accepted_similarity_pairs": accepted_pairs,

            "rejected_similarity_pairs": rejected_pairs,

            "incident_alerts": incident_alerts,

            "incident_intelligence_reports": incident_reports
        }


