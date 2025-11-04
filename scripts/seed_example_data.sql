-- SQL script to seed example Q&A pairs directly into the database
-- Note: This method does NOT generate embeddings automatically
-- Embeddings will need to be generated separately via the /generate-embedding endpoint
-- or by using the Python seed script instead

INSERT INTO qa_pairs (question, answer) VALUES
('What is your refund policy?', 'We offer a 30-day money-back guarantee. Refunds are processed within 5-7 business days after we receive the returned item. To request a refund, please contact our customer support team with your order number.'),
('How long does shipping take?', 'Standard shipping takes 5-10 business days. Express shipping is available for 2-3 business day delivery. International shipping may take 10-20 business days depending on the destination country.'),
('Do you offer free shipping?', 'Yes, we offer free standard shipping on orders over $50. For orders under $50, standard shipping costs $5.99. Express and international shipping options are available at additional costs.'),
('What payment methods do you accept?', 'We accept all major credit cards (Visa, Mastercard, American Express), PayPal, Apple Pay, Google Pay, and bank transfers. All payments are processed securely through encrypted channels.'),
('How can I track my order?', 'Once your order ships, you''ll receive a tracking number via email. You can use this tracking number on our website''s ''Track Order'' page or on the carrier''s website. You can also log into your account to view order status.'),
('Can I cancel my order?', 'Yes, you can cancel your order within 24 hours of placement if it hasn''t shipped yet. After that, you''ll need to wait for the order to arrive and then return it using our standard return process. Contact customer support for assistance.'),
('What is your return policy?', 'Items can be returned within 30 days of purchase in their original condition with tags attached. Items must be unworn, unused, and in original packaging. Some items like electronics may have different return windows. Please check product pages for specific return policies.'),
('How do I contact customer support?', 'You can reach our customer support team via email at support@company.com, phone at 1-800-COMPANY (available Monday-Friday 9am-6pm EST), or through the live chat on our website. We typically respond within 24 hours.'),
('Do you ship internationally?', 'Yes, we ship to over 50 countries worldwide. International shipping rates and delivery times vary by destination. Please note that customers are responsible for any customs duties or import taxes. Check our shipping page for specific country rates.'),
('What is your warranty policy?', 'Most products come with a 1-year manufacturer''s warranty covering defects in materials and workmanship. Extended warranties are available for purchase on select items. Warranty claims should be submitted through our customer support portal with proof of purchase.');

-- After inserting, you'll need to generate embeddings for these Q&A pairs
-- You can do this by calling the /generate-embedding endpoint for each ID
-- Or use the Python seed script which handles this automatically

