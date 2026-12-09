import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import javax.swing.*;
import javax.swing.border.EmptyBorder;
import javax.swing.border.LineBorder;
import javax.swing.table.DefaultTableCellRenderer;
import javax.swing.table.DefaultTableModel;
import javax.swing.table.JTableHeader;
import java.awt.*;
import java.awt.event.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.net.HttpURLConnection;
import java.net.Inet6Address;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.NetworkInterface;
import java.net.SocketException;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.List;
import java.util.concurrent.Executors;
import java.util.regex.Pattern;
import javax.imageio.ImageIO;

public class MobileTrackingSystem extends JFrame {

    private static final Color BG_MAIN = new Color(16, 17, 20);
    private static final Color BG_SEC = new Color(27, 29, 34);
    private static final Color GOLD_PRIMARY = new Color(212, 175, 55);
    private static final Color GOLD_LIGHT = new Color(242, 214, 117);
    private static final Color SILVER = new Color(192, 192, 192);
    private static final Color TEXT_SEC = new Color(146, 150, 158);
    private static final Color BORDER_COLOR = new Color(69, 70, 74);
    private static final Color SUCCESS = new Color(76, 175, 131);

    private static final String IP_API_URL = "https://ipwho.is/";
    private static final Pattern JSON_NUMBER = Pattern.compile("\"%s\"\\s*:\\s*(-?\\d+(?:\\.\\d+)?)");
    private static final Pattern JSON_STRING = Pattern.compile("\"%s\"\\s*:\\s*\"([^\"]*)\"");
    private static final Pattern IPV4_PATTERN = Pattern.compile(
            "^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$"
    );

    private final CardLayout cardLayout = new CardLayout();
    private final JPanel mainPanel = new JPanel(cardLayout);

    private int onboardingStep = 0;
    private JLabel stepTitleLabel, stepCounterLabel;
    private JTextArea stepDescriptionArea;
    private JPanel stepIndicatorPanel;
    private JButton onboardingNextButton, onboardingBackButton;

    private JTextField ipField;
    private JButton retrieveButton;
    private JButton ownPublicIpButton;
    private JButton deviceIpButton;
    private JLabel inputStatusLabel;

    private JTable ipResultTable;
    private DefaultTableModel ipResultModel;
    private JLabel ipResultHeader;
    private Map<String, String> currentIpResult = new LinkedHashMap<>();

    private HttpServer locationServer;
    private String locationBridgeToken;
    private JLabel locationStatusLabel;
    private JLabel locationCoordinatesLabel;

    private JTable historyTable;
    private DefaultTableModel historyModel;
    private final List<Map<String, String>> lookupHistory = new ArrayList<>();

    private final String[] STEP_TITLES = {
            "Step 1 — Identify the Mobile IP Address",
            "Step 2 — How to Get the IP Address",
            "Step 3 — Where to Paste the IP Address",
            "Step 4 — Completion & Result Display"
    };

    private final String[] STEP_DESCRIPTIONS = {
            "Every device connected to the internet is assigned a unique numeric address called an IP address.\n\n"
                    + "This IP identifies the network the device is currently using — either Wi-Fi or mobile data.\n\n"
                    + "IP geolocation estimates a network's approximate region and provider; it does not identify\n"
                    + "a device's exact physical location or the person using it.",
            "There are several ways to obtain the IP address:\n\n"
                    + "   • Visit  whatismyipaddress.com  or  ipinfo.io on the device.\n"
                    + "   • Search on Google for  \"what is my IP\".\n"
                    + "   • Use a terminal:  curl ifconfig.me\n\n"
                    + "Copy the IPv4 or IPv6 address (e.g., 157.51.104.34). Ensure you copy only the IP address.",
            "On the IP Address Input screen, you will see a single input field.\n\n"
                    + "   • Paste the IP address into that field.\n"
                    + "   • Press the  Retrieve  button.\n\n"
                    + "The system will validate the address and send a secure request to the IP information provider.\n"
                    + "and process the response. Invalid IPs will be rejected immediately.",
            "IP metadata appears in a clean, tabular format and can be exported as an image, JSON, or CSV.\n\n"
                    + "The Live Location Map uses OpenStreetMap. Your browser asks permission before sharing\n"
                    + "a one-time device location with this app. A location cannot reveal nearby users' IP addresses."
    };

    public MobileTrackingSystem() {
        setTitle("GODFREY - Mobile Tracking System (Java Desktop Edition)");
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        Dimension screenSize = Toolkit.getDefaultToolkit().getScreenSize();
        int windowWidth = Math.min(1280, screenSize.width - 48);
        int windowHeight = Math.min(850, screenSize.height - 80);
        setSize(windowWidth, windowHeight);
        setMinimumSize(new Dimension(Math.min(960, windowWidth), Math.min(650, windowHeight)));
        setLocationRelativeTo(null);
        setResizable(true);
        getContentPane().setBackground(BG_MAIN);

        mainPanel.add(buildWelcomeScreen(), "WELCOME");
        mainPanel.add(buildOnboardingScreen(), "ONBOARDING");
        mainPanel.add(buildMainNavScreen(), "NAVIGATION");
        mainPanel.add(buildIpInputScreen(), "IP_INPUT");
        mainPanel.add(buildIpResultScreen(), "IP_RESULT");
        mainPanel.add(buildGeoMapScreen(), "GEO_MAP");
        mainPanel.add(buildHistoryScreen(), "HISTORY");

        add(mainPanel);
        addWindowListener(new WindowAdapter() {
            @Override
            public void windowClosed(WindowEvent e) {
                if (locationServer != null) locationServer.stop(0);
            }
        });
        cardLayout.show(mainPanel, "WELCOME");
        setVisible(true);
    }

    private JPanel buildWelcomeScreen() {
        JPanel panel = new JPanel(new GridBagLayout());
        panel.setBackground(BG_MAIN);

        JPanel card = new JPanel();
        card.setLayout(new BoxLayout(card, BoxLayout.Y_AXIS));
        card.setBackground(BG_SEC);
        card.setBorder(BorderFactory.createCompoundBorder(
                new LineBorder(GOLD_PRIMARY, 1, true),
                new EmptyBorder(40, 60, 40, 60)));

        JLabel title = new JLabel("GODFREY");
        title.setFont(new Font("Serif", Font.BOLD, 36));
        title.setForeground(GOLD_PRIMARY);
        title.setAlignmentX(Component.CENTER_ALIGNMENT);

        JLabel subtitle = new JLabel("Mobile Tracking System — Java Desktop Edition");
        subtitle.setFont(new Font("SansSerif", Font.PLAIN, 15));
        subtitle.setForeground(SILVER);
        subtitle.setAlignmentX(Component.CENTER_ALIGNMENT);

        JLabel line = new JLabel("──────────────────────────────────────────");
        line.setForeground(BORDER_COLOR);
        line.setAlignmentX(Component.CENTER_ALIGNMENT);

        JTextArea desc = new JTextArea(
                "IP network metadata and opt-in device geolocation.\n"
                        + "Explore an interactive OpenStreetMap map or look up public IP information.");
        desc.setEditable(false);
        desc.setOpaque(false);
        desc.setForeground(TEXT_SEC);
        desc.setFont(new Font("SansSerif", Font.PLAIN, 14));
        desc.setAlignmentX(Component.CENTER_ALIGNMENT);
        desc.setBorder(new EmptyBorder(15, 0, 25, 0));

        JButton startBtn = createGoldButton("  Get Started  ");
        startBtn.setAlignmentX(Component.CENTER_ALIGNMENT);
        startBtn.addActionListener(e -> {
            onboardingStep = 0;
            refreshOnboarding();
            cardLayout.show(mainPanel, "ONBOARDING");
        });

        card.add(title);
        card.add(Box.createRigidArea(new Dimension(0, 5)));
        card.add(subtitle);
        card.add(Box.createRigidArea(new Dimension(0, 15)));
        card.add(line);
        card.add(desc);
        card.add(startBtn);

        panel.add(card);
        return panel;
    }

    private JPanel buildOnboardingScreen() {
        JPanel root = new JPanel(new BorderLayout());
        root.setBackground(BG_MAIN);
        root.setBorder(new EmptyBorder(25, 35, 25, 35));

        JPanel header = new JPanel();
        header.setLayout(new BoxLayout(header, BoxLayout.Y_AXIS));
        header.setBackground(BG_MAIN);

        JLabel title = new JLabel("Onboarding Guide");
        title.setFont(new Font("Serif", Font.BOLD, 26));
        title.setForeground(GOLD_PRIMARY);

        stepIndicatorPanel = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 0));
        stepIndicatorPanel.setBackground(BG_MAIN);

        JPanel topArea = new JPanel();
        topArea.setLayout(new BoxLayout(topArea, BoxLayout.Y_AXIS));
        topArea.setBackground(BG_MAIN);
        topArea.add(title);
        topArea.add(Box.createRigidArea(new Dimension(0, 10)));
        topArea.add(stepIndicatorPanel);

        JPanel card = new JPanel();
        card.setLayout(new BoxLayout(card, BoxLayout.Y_AXIS));
        card.setBackground(BG_SEC);
        card.setBorder(BorderFactory.createCompoundBorder(
                new LineBorder(BORDER_COLOR, 1, true),
                new EmptyBorder(25, 30, 25, 30)));

        stepCounterLabel = new JLabel();
        stepCounterLabel.setFont(new Font("SansSerif", Font.BOLD, 12));
        stepCounterLabel.setForeground(GOLD_LIGHT);

        stepTitleLabel = new JLabel();
        stepTitleLabel.setFont(new Font("Serif", Font.BOLD, 22));
        stepTitleLabel.setForeground(GOLD_PRIMARY);

        stepDescriptionArea = new JTextArea();
        stepDescriptionArea.setEditable(false);
        stepDescriptionArea.setOpaque(false);
        stepDescriptionArea.setLineWrap(true);
        stepDescriptionArea.setWrapStyleWord(true);
        stepDescriptionArea.setFont(new Font("SansSerif", Font.PLAIN, 14));
        stepDescriptionArea.setForeground(SILVER);
        stepDescriptionArea.setBorder(new EmptyBorder(15, 0, 0, 0));

        card.add(stepCounterLabel);
        card.add(Box.createRigidArea(new Dimension(0, 5)));
        card.add(stepTitleLabel);
        card.add(new JSeparator() {{ setForeground(BORDER_COLOR); setMaximumSize(new Dimension(Integer.MAX_VALUE, 1)); }});
        card.add(stepDescriptionArea);

        JPanel footer = new JPanel(new BorderLayout());
        footer.setBackground(BG_MAIN);
        footer.setBorder(new EmptyBorder(20, 0, 0, 0));

        onboardingBackButton = createSilverButton("  Back  ");
        onboardingBackButton.addActionListener(e -> {
            if (onboardingStep == 0) cardLayout.show(mainPanel, "WELCOME");
            else { onboardingStep--; refreshOnboarding(); }
        });

        onboardingNextButton = createGoldButton("  Next  ");
        onboardingNextButton.addActionListener(e -> {
            if (onboardingStep < STEP_TITLES.length - 1) {
                onboardingStep++;
                refreshOnboarding();
            } else {
                cardLayout.show(mainPanel, "NAVIGATION");
            }
        });

        JPanel leftBtn = new JPanel(new FlowLayout(FlowLayout.LEFT, 0, 0));
        leftBtn.setBackground(BG_MAIN);
        leftBtn.add(onboardingBackButton);

        JPanel rightBtn = new JPanel(new FlowLayout(FlowLayout.RIGHT, 0, 0));
        rightBtn.setBackground(BG_MAIN);
        rightBtn.add(onboardingNextButton);

        footer.add(leftBtn, BorderLayout.WEST);
        footer.add(rightBtn, BorderLayout.EAST);

        JPanel centerWrapper = new JPanel(new BorderLayout());
        centerWrapper.setBackground(BG_MAIN);
        centerWrapper.setBorder(new EmptyBorder(20, 0, 0, 0));
        centerWrapper.add(card, BorderLayout.CENTER);
        centerWrapper.add(footer, BorderLayout.SOUTH);

        root.add(topArea, BorderLayout.NORTH);
        root.add(centerWrapper, BorderLayout.CENTER);

        refreshOnboarding();
        return root;
    }

    private void refreshOnboarding() {
        stepCounterLabel.setText("STEP " + (onboardingStep + 1) + " OF " + STEP_TITLES.length);
        stepTitleLabel.setText(STEP_TITLES[onboardingStep]);
        stepDescriptionArea.setText(STEP_DESCRIPTIONS[onboardingStep]);

        stepIndicatorPanel.removeAll();
        for (int i = 0; i < STEP_TITLES.length; i++) {
            JLabel dot = new JLabel();
            dot.setOpaque(true);
            dot.setPreferredSize(new Dimension(i == onboardingStep ? 40 : 20, 6));
            dot.setBackground(i == onboardingStep ? GOLD_PRIMARY : (i < onboardingStep ? GOLD_LIGHT : BORDER_COLOR));
            stepIndicatorPanel.add(dot);
        }
        stepIndicatorPanel.revalidate();
        stepIndicatorPanel.repaint();

        onboardingNextButton.setText(onboardingStep == STEP_TITLES.length - 1 ? "  Proceed to Dashboard  " : "  Next  ");
        onboardingBackButton.setText(onboardingStep == 0 ? "  Back to Welcome  " : "  Back  ");
    }

    private JPanel buildMainNavScreen() {
        JPanel root = new JPanel(new BorderLayout());
        root.setBackground(BG_MAIN);
        root.setBorder(new EmptyBorder(40, 50, 40, 50));

        JLabel title = new JLabel("Main Dashboard");
        title.setFont(new Font("Serif", Font.BOLD, 28));
        title.setForeground(GOLD_PRIMARY);
        title.setHorizontalAlignment(SwingConstants.CENTER);
        title.setBorder(new EmptyBorder(0, 0, 30, 0));

        JPanel cardsPanel = new JPanel(new GridLayout(1, 3, 20, 0));
        cardsPanel.setBackground(BG_MAIN);

        JPanel ipCard = createModuleCard(
                "IP Address Geolocation",
                "Retrieve public network metadata for an IPv4 or IPv6 address.\nLocation is approximate and does not identify a device.",
                "  Retrieve IP Data  ",
                e -> cardLayout.show(mainPanel, "IP_INPUT")
        );

        JPanel geoCard = createModuleCard(
                "Live Location Map",
                "View an interactive OpenStreetMap map and share your\ncurrent location only after granting browser permission.",
                "  Open Location Map  ",
                e -> cardLayout.show(mainPanel, "GEO_MAP")
        );

        JPanel historyCard = createModuleCard(
                "Lookup History",
                "Review recent IP metadata lookups from this session.\nSelect, export, or clear previous records.",
                "  Open History  ",
                e -> cardLayout.show(mainPanel, "HISTORY")
        );

        cardsPanel.add(ipCard);
        cardsPanel.add(geoCard);
        cardsPanel.add(historyCard);

        root.add(title, BorderLayout.NORTH);
        root.add(cardsPanel, BorderLayout.CENTER);
        return root;
    }

    private JPanel createModuleCard(String title, String desc, String btnText, ActionListener action) {
        JPanel card = new JPanel();
        card.setLayout(new BoxLayout(card, BoxLayout.Y_AXIS));
        card.setBackground(BG_SEC);
        card.setBorder(BorderFactory.createCompoundBorder(
                new LineBorder(BORDER_COLOR, 1, true),
                new EmptyBorder(30, 25, 30, 25)));

        JLabel t = new JLabel(title);
        t.setFont(new Font("Serif", Font.BOLD, 22));
        t.setForeground(GOLD_LIGHT);
        t.setAlignmentX(Component.CENTER_ALIGNMENT);

        JTextArea d = new JTextArea(desc);
        d.setEditable(false);
        d.setOpaque(false);
        d.setLineWrap(true);
        d.setWrapStyleWord(true);
        d.setForeground(SILVER);
        d.setFont(new Font("SansSerif", Font.PLAIN, 14));
        d.setAlignmentX(Component.CENTER_ALIGNMENT);
        d.setMaximumSize(new Dimension(Integer.MAX_VALUE, 120));
        d.setBorder(new EmptyBorder(15, 0, 25, 0));

        JButton btn = createGoldButton(btnText);
        btn.setAlignmentX(Component.CENTER_ALIGNMENT);
        btn.addActionListener(action);

        card.add(t);
        card.add(d);
        card.add(Box.createVerticalGlue());
        card.add(btn);

        return card;
    }

    private JPanel buildIpInputScreen() {
        JPanel root = new JPanel(new GridBagLayout());
        root.setBackground(BG_MAIN);

        JPanel card = new JPanel();
        card.setLayout(new BoxLayout(card, BoxLayout.Y_AXIS));
        card.setBackground(BG_SEC);
        card.setBorder(BorderFactory.createCompoundBorder(
                new LineBorder(GOLD_PRIMARY, 1, true),
                new EmptyBorder(40, 60, 40, 60)));

        JLabel title = new JLabel("IP Address Retrieval");
        title.setFont(new Font("Serif", Font.BOLD, 26));
        title.setForeground(GOLD_PRIMARY);
        title.setAlignmentX(Component.CENTER_ALIGNMENT);

        ipField = new JTextField();
        ipField.setMaximumSize(new Dimension(400, 45));
        ipField.setFont(new Font("Monospaced", Font.BOLD, 18));
        ipField.setHorizontalAlignment(JTextField.CENTER);
        ipField.setBackground(BG_MAIN);
        ipField.setForeground(GOLD_LIGHT);
        ipField.setCaretColor(GOLD_PRIMARY);
        ipField.setBorder(BorderFactory.createCompoundBorder(
                new LineBorder(BORDER_COLOR, 2, true),
                new EmptyBorder(5, 10, 5, 10)));
        ipField.addActionListener(e -> processIpInput());

        inputStatusLabel = new JLabel(" ");
        inputStatusLabel.setFont(new Font("SansSerif", Font.BOLD, 12));
        inputStatusLabel.setForeground(new Color(255, 100, 100));
        inputStatusLabel.setAlignmentX(Component.CENTER_ALIGNMENT);

        JTextArea lookupPrivacyNote = new JTextArea(
                "Public IP lookup is sent over HTTPS to ipwho.is; local interface IPs stay on this computer.\n"
                + "The public address may be your router, VPN, or carrier gateway. Geolocation is approximate.");
        lookupPrivacyNote.setEditable(false);
        lookupPrivacyNote.setOpaque(false);
        lookupPrivacyNote.setLineWrap(true);
        lookupPrivacyNote.setWrapStyleWord(true);
        lookupPrivacyNote.setForeground(TEXT_SEC);
        lookupPrivacyNote.setFont(new Font("SansSerif", Font.PLAIN, 12));
        lookupPrivacyNote.setAlignmentX(Component.CENTER_ALIGNMENT);
        lookupPrivacyNote.setMaximumSize(new Dimension(460, 60));

        retrieveButton = createGoldButton("  Retrieve Metadata  ");
        retrieveButton.setAlignmentX(Component.CENTER_ALIGNMENT);
        retrieveButton.addActionListener(e -> processIpInput());

        ownPublicIpButton = createSilverButton("  Fetch My Public IP  ");
        ownPublicIpButton.setAlignmentX(Component.CENTER_ALIGNMENT);
        ownPublicIpButton.addActionListener(e -> lookupOwnIp());

        deviceIpButton = createSilverButton("  Detect This Device's IPs  ");
        deviceIpButton.setAlignmentX(Component.CENTER_ALIGNMENT);
        deviceIpButton.addActionListener(e -> detectDeviceIpAddresses());

        JButton backBtn = createSilverButton("  Back to Dashboard  ");
        backBtn.setAlignmentX(Component.CENTER_ALIGNMENT);
        backBtn.addActionListener(e -> cardLayout.show(mainPanel, "NAVIGATION"));

        card.add(title);
        card.add(Box.createRigidArea(new Dimension(0, 30)));
        card.add(ipField);
        card.add(Box.createRigidArea(new Dimension(0, 10)));
        card.add(inputStatusLabel);
        card.add(Box.createRigidArea(new Dimension(0, 8)));
        card.add(lookupPrivacyNote);
        card.add(Box.createRigidArea(new Dimension(0, 20)));
        card.add(retrieveButton);
        card.add(Box.createRigidArea(new Dimension(0, 12)));
        card.add(ownPublicIpButton);
        card.add(Box.createRigidArea(new Dimension(0, 10)));
        card.add(deviceIpButton);
        card.add(Box.createRigidArea(new Dimension(0, 15)));
        card.add(backBtn);

        root.add(card);
        return root;
    }

    private void processIpInput() {
        String ip = ipField.getText().trim();
        if (!isValidIpAddress(ip)) {
            inputStatusLabel.setForeground(new Color(255, 100, 100));
            inputStatusLabel.setText("Invalid IPv4 or IPv6 address.");
            return;
        }

        inputStatusLabel.setForeground(GOLD_LIGHT);
        inputStatusLabel.setText("Processing API Request...");
        setIpActionsEnabled(false);

        new SwingWorker<Map<String, String>, Void>() {
            private String error = null;
            @Override
            protected Map<String, String> doInBackground() {
                try { return fetchIpMetadata(ip); }
                catch (Exception ex) { error = ex.getMessage(); return null; }
            }
            @Override
            protected void done() {
                setIpActionsEnabled(true);
                try {
                    Map<String, String> data = get();
                    if (data == null) {
                        inputStatusLabel.setForeground(new Color(255, 100, 100));
                        inputStatusLabel.setText("Failed: " + error);
                        return;
                    }
                    inputStatusLabel.setForeground(SUCCESS);
                    inputStatusLabel.setText("IP metadata lookup completed.");
                    displayIpResults(ip, data);
                } catch (Exception ex) {
                    inputStatusLabel.setForeground(new Color(255, 100, 100));
                    inputStatusLabel.setText("Error: " + ex.getMessage());
                }
            }
        }.execute();
    }

    private boolean isValidIpAddress(String ip) {
        if (ip == null || ip.isEmpty()) return false;
        if (IPV4_PATTERN.matcher(ip).matches()) return true;
        if (!ip.contains(":")) return false;
        try {
            return InetAddress.getByName(ip) instanceof Inet6Address;
        } catch (Exception ex) {
            return false;
        }
    }

    private void lookupOwnIp() {
        ipField.setText("");
        inputStatusLabel.setForeground(GOLD_LIGHT);
        inputStatusLabel.setText("Detecting the public IP seen by the provider...");
        setIpActionsEnabled(false);

        new SwingWorker<Map<String, String>, Void>() {
            private String error = null;
            @Override
            protected Map<String, String> doInBackground() {
                try { return fetchIpMetadata(""); }
                catch (Exception ex) { error = ex.getMessage(); return null; }
            }
            @Override
            protected void done() {
                setIpActionsEnabled(true);
                try {
                    Map<String, String> data = get();
                    if (data == null) {
                        inputStatusLabel.setForeground(new Color(255, 100, 100));
                        inputStatusLabel.setText("Failed: " + error);
                        return;
                    }
                    String query = data.get("query");
                    ipField.setText(query == null ? "" : query);
                    inputStatusLabel.setForeground(SUCCESS);
                    inputStatusLabel.setText("Public egress IP detected (may be a router, VPN, or carrier address).");
                    displayIpResults(query == null ? "public IP" : query, data);
                } catch (Exception ex) {
                    inputStatusLabel.setForeground(new Color(255, 100, 100));
                    inputStatusLabel.setText("Error: " + ex.getMessage());
                }
            }
        }.execute();
    }

    private void detectDeviceIpAddresses() {
        inputStatusLabel.setForeground(GOLD_LIGHT);
        inputStatusLabel.setText("Reading active network interfaces on this computer...");
        setIpActionsEnabled(false);

        new SwingWorker<Map<String, String>, Void>() {
            private String error;

            @Override
            protected Map<String, String> doInBackground() {
                try {
                    return getDeviceIpAddresses();
                } catch (Exception ex) {
                    error = ex.getMessage();
                    return null;
                }
            }

            @Override
            protected void done() {
                setIpActionsEnabled(true);
                try {
                    Map<String, String> addresses = get();
                    if (addresses == null) {
                        inputStatusLabel.setForeground(new Color(255, 100, 100));
                        inputStatusLabel.setText("Could not read device IP addresses: " + error);
                        return;
                    }
                    inputStatusLabel.setForeground(SUCCESS);
                    inputStatusLabel.setText("Found local IP addresses; they were read locally and not sent to a provider.");
                    displayDeviceIpResults(addresses);
                } catch (Exception ex) {
                    inputStatusLabel.setForeground(new Color(255, 100, 100));
                    inputStatusLabel.setText("Error: " + ex.getMessage());
                }
            }
        }.execute();
    }

    private Map<String, String> getDeviceIpAddresses() throws SocketException {
        Enumeration<NetworkInterface> interfaces = NetworkInterface.getNetworkInterfaces();
        if (interfaces == null) throw new SocketException("No network interfaces were found.");

        Map<String, List<String>> addressesByInterface = new LinkedHashMap<>();
        while (interfaces.hasMoreElements()) {
            NetworkInterface networkInterface = interfaces.nextElement();
            if (!networkInterface.isUp() || networkInterface.isLoopback()) continue;

            String interfaceName = networkInterface.getDisplayName();
            if (interfaceName == null || interfaceName.trim().isEmpty()) {
                interfaceName = networkInterface.getName();
            }
            Enumeration<InetAddress> addresses = networkInterface.getInetAddresses();
            while (addresses.hasMoreElements()) {
                InetAddress address = addresses.nextElement();
                if (address.isAnyLocalAddress() || address.isLoopbackAddress() || address.isMulticastAddress()) {
                    continue;
                }
                String version = address instanceof Inet6Address ? "IPv6" : "IPv4";
                String rowLabel = interfaceName + " (" + version + ")";
                addressesByInterface.computeIfAbsent(rowLabel, key -> new ArrayList<>())
                        .add(address.getHostAddress());
            }
        }

        if (addressesByInterface.isEmpty()) {
            throw new SocketException("No active non-loopback IP addresses were found.");
        }

        Map<String, String> result = new LinkedHashMap<>();
        for (Map.Entry<String, List<String>> entry : addressesByInterface.entrySet()) {
            result.put(entry.getKey(), String.join(", ", entry.getValue()));
        }
        return result;
    }

    private void setIpActionsEnabled(boolean enabled) {
        retrieveButton.setEnabled(enabled);
        ownPublicIpButton.setEnabled(enabled);
        deviceIpButton.setEnabled(enabled);
    }

    private Map<String, String> fetchIpMetadata(String ip) throws Exception {
        HttpURLConnection conn = (HttpURLConnection) URI.create(IP_API_URL + ip).toURL().openConnection();
        conn.setRequestMethod("GET");
        conn.setConnectTimeout(8000);
        conn.setReadTimeout(8000);
        try {
            if (conn.getResponseCode() != 200) throw new Exception("HTTP " + conn.getResponseCode());

            StringBuilder raw = new StringBuilder();
            try (BufferedReader reader = new BufferedReader(
                    new InputStreamReader(conn.getInputStream(), StandardCharsets.UTF_8))) {
                String line;
                while ((line = reader.readLine()) != null) raw.append(line);
            }

            Map<String, String> map = new LinkedHashMap<>();
            String body = raw.toString().trim();
            if (body.startsWith("{")) body = body.substring(1);
            if (body.endsWith("}")) body = body.substring(0, body.length() - 1);

            int i = 0, n = body.length();
            while (i < n) {
                while (i < n && Character.isWhitespace(body.charAt(i))) i++;
                if (i >= n || body.charAt(i) != '"') { i++; continue; }
                i++;
                StringBuilder k = new StringBuilder();
                while (i < n && body.charAt(i) != '"') { k.append(body.charAt(i)); i++; }
                i++;
                while (i < n && body.charAt(i) != ':') i++;
                i++;
                while (i < n && Character.isWhitespace(body.charAt(i))) i++;

                if (i < n && body.charAt(i) == '{') {
                    i++;
                    continue;
                }

                String v;
                if (i < n && body.charAt(i) == '"') {
                    i++;
                    StringBuilder val = new StringBuilder();
                    while (i < n && body.charAt(i) != '"') {
                        if (body.charAt(i) == '\\' && i + 1 < n) { val.append(body.charAt(i + 1)); i += 2; }
                        else { val.append(body.charAt(i)); i++; }
                    }
                    i++;
                    v = val.toString();
                } else {
                    StringBuilder val = new StringBuilder();
                    while (i < n && body.charAt(i) != ',' && body.charAt(i) != '}') { val.append(body.charAt(i)); i++; }
                    v = val.toString().trim();
                }
                map.put(k.toString(), v);
                while (i < n && body.charAt(i) != ',') i++;
                if (i < n) i++;
            }
            if (!"true".equalsIgnoreCase(map.get("success"))) {
                String message = map.get("message");
                throw new Exception(message == null ? "IP lookup failed." : message);
            }
            map.put("query", map.get("ip"));
            map.put("status", "success");
            map.put("regionName", map.get("region"));
            map.put("zip", map.get("postal"));
            map.put("lat", map.get("latitude"));
            map.put("lon", map.get("longitude"));
            map.put("as", map.get("asn"));
            map.put("timezone", map.get("id"));
            return map;
        } finally {
            conn.disconnect();
        }
    }

    private JPanel buildIpResultScreen() {
        JPanel root = new JPanel(new BorderLayout(0, 15));
        root.setBackground(BG_MAIN);
        root.setBorder(new EmptyBorder(25, 35, 25, 35));

        ipResultHeader = new JLabel("IP Metadata Report");
        ipResultHeader.setFont(new Font("Serif", Font.BOLD, 26));
        ipResultHeader.setForeground(GOLD_PRIMARY);
        ipResultHeader.setHorizontalAlignment(SwingConstants.CENTER);

        ipResultModel = new DefaultTableModel(new Object[]{"Attribute", "Value"}, 0) {
            @Override public boolean isCellEditable(int r, int c) { return false; }
        };
        ipResultTable = new JTable(ipResultModel);
        styleTable(ipResultTable);

        JScrollPane scrollPane = new JScrollPane(ipResultTable);
        scrollPane.setBorder(new LineBorder(BORDER_COLOR, 1, true));
        scrollPane.getViewport().setBackground(BG_SEC);

        JPanel footer = new JPanel(new FlowLayout(FlowLayout.CENTER, 15, 0));
        footer.setBackground(BG_MAIN);

        JButton saveImgBtn = createGoldButton("  Export as Image  ");
        JButton saveCsvBtn = createSilverButton("  Export as CSV  ");
        JButton saveJsonBtn = createSilverButton("  Export as JSON  ");
        JButton copyBtn = createSilverButton("  Copy Summary  ");
        JButton backBtn = createSilverButton("  Back to Dashboard  ");

        saveImgBtn.addActionListener(e -> exportAsImage(ipResultTable));
        saveCsvBtn.addActionListener(e -> exportAsCsv());
        saveJsonBtn.addActionListener(e -> exportAsJson());
        copyBtn.addActionListener(e -> copyResultSummary());
        backBtn.addActionListener(e -> cardLayout.show(mainPanel, "NAVIGATION"));

        footer.add(saveImgBtn);
        footer.add(saveCsvBtn);
        footer.add(saveJsonBtn);
        footer.add(copyBtn);
        footer.add(backBtn);

        root.add(ipResultHeader, BorderLayout.NORTH);
        root.add(scrollPane, BorderLayout.CENTER);
        root.add(footer, BorderLayout.SOUTH);
        return root;
    }

    private void displayIpResults(String ip, Map<String, String> data) {
        currentIpResult.clear();
        currentIpResult.putAll(data);
        if (lookupHistory.size() >= 25) lookupHistory.remove(0);
        lookupHistory.add(new LinkedHashMap<>(currentIpResult));
        refreshHistory();
        ipResultHeader.setText("Metadata Report for " + ip);
        ipResultModel.setRowCount(0);

        String[] keys = {"query", "type", "status", "continent", "country", "regionName", "city", "zip", "lat", "lon", "timezone", "currency", "isp", "org", "as", "mobile", "proxy", "hosting"};
        String[] names = {"IP Address", "IP Version", "Status", "Continent", "Country", "Region", "City", "ZIP Code", "Latitude", "Longitude", "Timezone", "Currency", "ISP", "Organization", "AS Number", "Mobile Network", "Proxy / VPN", "Hosting"};

        for (int i = 0; i < keys.length; i++) {
            String key = keys[i];
            if (data.containsKey(key)) {
                String val = data.get(key);
                if (val == null || val.isEmpty() || "null".equalsIgnoreCase(val)) val = "—";
                if (key.equals("mobile") || key.equals("proxy") || key.equals("hosting")) {
                    val = "true".equalsIgnoreCase(val) ? "Yes" : "No";
                }
                ipResultModel.addRow(new Object[]{names[i], val});
            }
        }
        cardLayout.show(mainPanel, "IP_RESULT");
    }

    private void displayDeviceIpResults(Map<String, String> addresses) {
        currentIpResult.clear();
        currentIpResult.putAll(addresses);
        ipResultHeader.setText("This Computer - Local Network IP Addresses");
        ipResultModel.setRowCount(0);
        for (Map.Entry<String, String> entry : addresses.entrySet()) {
            ipResultModel.addRow(new Object[]{entry.getKey(), entry.getValue()});
        }
        cardLayout.show(mainPanel, "IP_RESULT");
    }

    private JPanel buildGeoMapScreen() {
        JPanel root = new JPanel(new BorderLayout(0, 22));
        root.setBackground(BG_MAIN);
        root.setBorder(new EmptyBorder(32, 48, 32, 48));

        JLabel title = new JLabel("Live Location Map");
        title.setFont(new Font("Serif", Font.BOLD, 30));
        title.setForeground(GOLD_PRIMARY);
        title.setHorizontalAlignment(SwingConstants.CENTER);

        JPanel content = new JPanel();
        content.setLayout(new BoxLayout(content, BoxLayout.Y_AXIS));
        content.setBackground(BG_SEC);
        content.setBorder(BorderFactory.createCompoundBorder(
                new LineBorder(BORDER_COLOR, 1, true),
                new EmptyBorder(34, 42, 34, 42)));

        JLabel mapTitle = new JLabel("OpenStreetMap + Leaflet");
        mapTitle.setFont(new Font("SansSerif", Font.BOLD, 22));
        mapTitle.setForeground(GOLD_LIGHT);
        mapTitle.setAlignmentX(Component.CENTER_ALIGNMENT);

        JTextArea explanation = new JTextArea(
                "Open the interactive map in your default browser. Choose “Locate me” there to trigger\n"
                + "the browser's location-permission prompt, then explicitly send the one-time position\n"
                + "back to this desktop app. You can also click the map to select a point manually.");
        explanation.setEditable(false);
        explanation.setOpaque(false);
        explanation.setLineWrap(true);
        explanation.setWrapStyleWord(true);
        explanation.setForeground(SILVER);
        explanation.setFont(new Font("SansSerif", Font.PLAIN, 15));
        explanation.setAlignmentX(Component.CENTER_ALIGNMENT);
        explanation.setMaximumSize(new Dimension(760, 90));

        locationCoordinatesLabel = new JLabel("No location shared");
        locationCoordinatesLabel.setFont(new Font("Monospaced", Font.BOLD, 15));
        locationCoordinatesLabel.setForeground(GOLD_LIGHT);
        locationCoordinatesLabel.setAlignmentX(Component.CENTER_ALIGNMENT);

        locationStatusLabel = new JLabel("Your location is not requested until you choose Locate me in the browser.");
        locationStatusLabel.setFont(new Font("SansSerif", Font.PLAIN, 13));
        locationStatusLabel.setForeground(TEXT_SEC);
        locationStatusLabel.setAlignmentX(Component.CENTER_ALIGNMENT);

        JButton openMapButton = createGoldButton("  Open Interactive Leaflet Map  ");
        openMapButton.setAlignmentX(Component.CENTER_ALIGNMENT);
        openMapButton.addActionListener(e -> openInteractiveMap());

        JButton ipLookupButton = createSilverButton("  Look Up My Public IP  ");
        ipLookupButton.setAlignmentX(Component.CENTER_ALIGNMENT);
        ipLookupButton.addActionListener(e -> {
            cardLayout.show(mainPanel, "IP_INPUT");
            lookupOwnIp();
        });

        JButton backButton = createSilverButton("  Back to Dashboard  ");
        backButton.setAlignmentX(Component.CENTER_ALIGNMENT);
        backButton.addActionListener(e -> cardLayout.show(mainPanel, "NAVIGATION"));

        JTextArea privacyNote = new JTextArea(
                "Privacy: Coordinates are sent to this app over your computer's loopback interface only.\n"
                + "Map tiles are loaded from OpenStreetMap, which receives normal tile requests for the\n"
                + "visible map area. This tool cannot discover other people's devices or IP addresses.");
        privacyNote.setEditable(false);
        privacyNote.setOpaque(false);
        privacyNote.setLineWrap(true);
        privacyNote.setWrapStyleWord(true);
        privacyNote.setForeground(TEXT_SEC);
        privacyNote.setFont(new Font("SansSerif", Font.PLAIN, 12));
        privacyNote.setAlignmentX(Component.CENTER_ALIGNMENT);
        privacyNote.setMaximumSize(new Dimension(760, 72));

        content.add(mapTitle);
        content.add(Box.createVerticalStrut(18));
        content.add(explanation);
        content.add(Box.createVerticalStrut(26));
        content.add(openMapButton);
        content.add(Box.createVerticalStrut(22));
        content.add(locationCoordinatesLabel);
        content.add(Box.createVerticalStrut(8));
        content.add(locationStatusLabel);
        content.add(Box.createVerticalStrut(22));
        content.add(ipLookupButton);
        content.add(Box.createVerticalStrut(24));
        content.add(privacyNote);
        content.add(Box.createVerticalGlue());
        content.add(backButton);

        root.add(title, BorderLayout.NORTH);
        root.add(content, BorderLayout.CENTER);
        return root;
    }

    private void openInteractiveMap() {
        try {
            if (locationServer == null) startLocationBridge();
            if (!Desktop.isDesktopSupported() || !Desktop.getDesktop().isSupported(Desktop.Action.BROWSE)) {
                throw new IOException("This computer does not have a supported default web browser.");
            }
            Desktop.getDesktop().browse(URI.create("http://127.0.0.1:"
                    + locationServer.getAddress().getPort() + "/map"));
            locationStatusLabel.setText("Map opened. Choose Locate me in the browser to request device permission.");
        } catch (Exception ex) {
            locationStatusLabel.setText("Could not open the map: " + ex.getMessage());
            JOptionPane.showMessageDialog(this, "Could not open the interactive map: " + ex.getMessage(),
                    "Map Error", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void startLocationBridge() throws IOException {
        locationBridgeToken = UUID.randomUUID().toString();
        locationServer = HttpServer.create(
                new InetSocketAddress(InetAddress.getByName("127.0.0.1"), 0), 0);
        locationServer.setExecutor(Executors.newCachedThreadPool(runnable -> {
            Thread thread = new Thread(runnable, "location-map-bridge");
            thread.setDaemon(true);
            return thread;
        }));
        locationServer.createContext("/map", exchange -> {
            if (!"GET".equals(exchange.getRequestMethod()) || !isExpectedHost(exchange)) {
                sendHttpResponse(exchange, 404, "text/plain; charset=utf-8", "Not found");
                return;
            }
            String nonce = locationBridgeToken;
            exchange.getResponseHeaders().set("Content-Security-Policy",
                    "default-src 'self'; script-src 'self' https://unpkg.com 'nonce-" + nonce
                            + "'; style-src 'self' https://unpkg.com 'unsafe-inline'; "
                            + "img-src 'self' data: https://unpkg.com https://tile.openstreetmap.org; "
                            + "connect-src 'self'; object-src 'none'; base-uri 'none'");
            sendHttpResponse(exchange, 200, "text/html; charset=utf-8",
                    buildLeafletPage().replace("__TOKEN__", nonce));
        });
        locationServer.createContext("/location", exchange -> handleLocationPost(exchange));
        locationServer.start();
    }

    private boolean isExpectedHost(HttpExchange exchange) {
        String expectedHost = "127.0.0.1:" + locationServer.getAddress().getPort();
        return expectedHost.equalsIgnoreCase(exchange.getRequestHeaders().getFirst("Host"));
    }

    private void handleLocationPost(HttpExchange exchange) throws IOException {
        if (!"POST".equals(exchange.getRequestMethod()) || !isExpectedHost(exchange)) {
            sendHttpResponse(exchange, 404, "text/plain; charset=utf-8", "Not found");
            return;
        }
        String expectedOrigin = "http://127.0.0.1:" + locationServer.getAddress().getPort();
        String contentType = exchange.getRequestHeaders().getFirst("Content-Type");
        String origin = exchange.getRequestHeaders().getFirst("Origin");
        if (contentType == null || !contentType.startsWith("application/json")
                || !expectedOrigin.equals(origin)) {
            sendHttpResponse(exchange, 403, "text/plain; charset=utf-8", "Request rejected");
            return;
        }

        String body;
        try {
            body = readRequestBody(exchange.getRequestBody(), 4096);
        } catch (IOException ex) {
            sendHttpResponse(exchange, 413, "text/plain; charset=utf-8", "Request body is too large");
            return;
        }
        String token = jsonString(body, "token");
        Double latitude = jsonNumber(body, "lat");
        Double longitude = jsonNumber(body, "lon");
        Double accuracy = jsonNumber(body, "accuracy");
        if (!locationBridgeToken.equals(token) || latitude == null || longitude == null
                || !Double.isFinite(latitude) || !Double.isFinite(longitude)
                || latitude < -90 || latitude > 90 || longitude < -180 || longitude > 180
                || (accuracy != null && (!Double.isFinite(accuracy) || accuracy < 0))) {
            sendHttpResponse(exchange, 400, "text/plain; charset=utf-8", "Invalid location payload");
            return;
        }

        final double lat = latitude;
        final double lon = longitude;
        final double accuracyMeters = accuracy == null ? -1 : accuracy;
        SwingUtilities.invokeLater(() -> {
            locationCoordinatesLabel.setText(String.format("Latitude %.6f  |  Longitude %.6f", lat, lon));
            locationStatusLabel.setText(accuracyMeters >= 0
                    ? String.format("One-time browser location shared (reported accuracy: %.0f m).", accuracyMeters)
                    : "Selected map point shared; device GPS was not requested.");
        });
        sendHttpResponse(exchange, 200, "application/json; charset=utf-8", "{\"ok\":true}");
    }

    private String readRequestBody(InputStream input, int maxLength) throws IOException {
        StringBuilder body = new StringBuilder();
        try (InputStreamReader reader = new InputStreamReader(input, StandardCharsets.UTF_8)) {
            char[] buffer = new char[512];
            int count;
            while ((count = reader.read(buffer)) != -1) {
                if (body.length() + count > maxLength) throw new IOException("Request body is too large.");
                body.append(buffer, 0, count);
            }
        }
        return body.toString();
    }

    private Double jsonNumber(String json, String key) {
        java.util.regex.Matcher matcher = Pattern.compile(String.format(JSON_NUMBER.pattern(), key)).matcher(json);
        if (!matcher.find()) return null;
        try {
            return Double.valueOf(matcher.group(1));
        } catch (NumberFormatException ex) {
            return null;
        }
    }

    private String jsonString(String json, String key) {
        java.util.regex.Matcher matcher = Pattern.compile(String.format(JSON_STRING.pattern(), key)).matcher(json);
        return matcher.find() ? matcher.group(1) : null;
    }

    private void sendHttpResponse(HttpExchange exchange, int status, String contentType, String body)
            throws IOException {
        byte[] response = body.getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", contentType);
        exchange.getResponseHeaders().set("Cache-Control", "no-store");
        exchange.sendResponseHeaders(status, response.length);
        try (OutputStream output = exchange.getResponseBody()) {
            output.write(response);
        }
    }

    private String buildLeafletPage() {
        return "<!doctype html>\n"
                + "<html lang=\"en\"><head><meta charset=\"utf-8\">\n"
                + "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
                + "<title>GODFREY - OpenStreetMap</title>\n"
                + "<link rel=\"stylesheet\" href=\"https://unpkg.com/leaflet@1.9.4/dist/leaflet.css\" "
                + "integrity=\"sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=\" crossorigin=\"\">\n"
                + "<style>html,body{height:100%;margin:0;font:15px Arial,sans-serif;background:#101114;color:#eee}"
                + "header{padding:12px 18px;background:#1b1d22;display:flex;gap:12px;align-items:center;flex-wrap:wrap}"
                + "button{padding:9px 14px;border:0;border-radius:4px;background:#d4af37;color:#101114;font-weight:bold;cursor:pointer}"
                + "#status{color:#f2d675}#map{height:calc(100% - 112px);min-height:320px}"
                + "footer{padding:8px 14px;color:#bbb;font-size:12px}</style></head>\n"
                + "<body><header><strong>OpenStreetMap location</strong>"
                + "<button id=\"locate\">Locate me (ask permission)</button>"
                + "<button id=\"share\" disabled>Share selected point with desktop app</button>"
                + "<span id=\"status\">Location is not requested.</span></header><div id=\"map\"></div>"
                + "<footer>Location is requested only after you press Locate me. Select a map point or share the "
                + "one-time device location. Map tiles: © OpenStreetMap contributors.</footer>\n"
                + "<script src=\"https://unpkg.com/leaflet@1.9.4/dist/leaflet.js\" "
                + "integrity=\"sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=\" crossorigin=\"\"></script>\n"
                + "<script nonce=\"__TOKEN__\">(function(){'use strict';"
                + "var map=L.map('map').setView([20,0],2), marker=null, accuracyCircle=null, selected=null;"
                + "L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',"
                + "{maxZoom:19,attribution:'&copy; <a href=\"https://www.openstreetmap.org/copyright\">OpenStreetMap contributors</a>'})"
                + ".addTo(map);"
                + "function selectPoint(lat,lon,accuracy){selected={lat:lat,lon:lon,accuracy:accuracy};"
                + "if(marker)map.removeLayer(marker);if(accuracyCircle)map.removeLayer(accuracyCircle);"
                + "marker=L.marker([lat,lon]).addTo(map);if(accuracy!==null)"
                + "accuracyCircle=L.circle([lat,lon],{radius:accuracy,color:'#d4af37'}).addTo(map);"
                + "document.getElementById('share').disabled=false;"
                + "document.getElementById('status').textContent='Selected '+lat.toFixed(6)+', '+lon.toFixed(6)"
                + "+(accuracy!==null?' ('+Math.round(accuracy)+' m accuracy).':' (map point).');"
                + "}"
                + "map.on('click',function(e){selectPoint(e.latlng.lat,e.latlng.lng,null);});"
                + "document.getElementById('locate').onclick=function(){"
                + "if(!navigator.geolocation){document.getElementById('status').textContent='Geolocation is unavailable in this browser.';return;}"
                + "document.getElementById('status').textContent='Waiting for browser location permission...';"
                + "navigator.geolocation.getCurrentPosition(function(p){var c=p.coords;selectPoint(c.latitude,c.longitude,c.accuracy);"
                + "map.setView([c.latitude,c.longitude],16);},function(e){document.getElementById('status').textContent="
                + "'Location unavailable: '+e.message;},{enableHighAccuracy:true,timeout:20000,maximumAge:0});};"
                + "document.getElementById('share').onclick=async function(){if(!selected)return;"
                + "document.getElementById('status').textContent='Sending location to this desktop app...';"
                + "try{var r=await fetch('/location',{method:'POST',headers:{'Content-Type':'application/json'},"
                + "body:JSON.stringify({token:'__TOKEN__',lat:selected.lat,lon:selected.lon,accuracy:selected.accuracy})});"
                + "if(!r.ok)throw new Error('HTTP '+r.status);document.getElementById('status').textContent="
                + "'Location shared with the desktop app.';}catch(e){document.getElementById('status').textContent="
                + "'Could not share location: '+e.message;}};setTimeout(function(){map.invalidateSize();},100);})();</script>"
                + "</body></html>";
    }

    private JPanel buildHistoryScreen() {
        JPanel root = new JPanel(new BorderLayout(0, 15));
        root.setBackground(BG_MAIN);
        root.setBorder(new EmptyBorder(25, 35, 25, 35));

        JLabel header = new JLabel("Lookup History");
        header.setFont(new Font("Serif", Font.BOLD, 26));
        header.setForeground(GOLD_PRIMARY);
        header.setHorizontalAlignment(SwingConstants.CENTER);

        historyModel = new DefaultTableModel(
                new Object[]{"IP Address", "Country", "City", "ISP", "Coordinates"}, 0) {
            @Override public boolean isCellEditable(int r, int c) { return false; }
        };
        historyTable = new JTable(historyModel);
        styleTable(historyTable);
        historyTable.setSelectionMode(ListSelectionModel.SINGLE_SELECTION);

        JScrollPane scrollPane = new JScrollPane(historyTable);
        scrollPane.setBorder(new LineBorder(BORDER_COLOR, 1, true));
        scrollPane.getViewport().setBackground(BG_SEC);

        JPanel footer = new JPanel(new FlowLayout(FlowLayout.CENTER, 15, 0));
        footer.setBackground(BG_MAIN);
        JButton openBtn = createGoldButton("  Open Selected  ");
        JButton clearBtn = createSilverButton("  Clear History  ");
        JButton backBtn = createSilverButton("  Back to Dashboard  ");

        openBtn.addActionListener(e -> openSelectedHistory());
        clearBtn.addActionListener(e -> {
            lookupHistory.clear();
            refreshHistory();
        });
        backBtn.addActionListener(e -> cardLayout.show(mainPanel, "NAVIGATION"));

        footer.add(openBtn);
        footer.add(clearBtn);
        footer.add(backBtn);

        root.add(header, BorderLayout.NORTH);
        root.add(scrollPane, BorderLayout.CENTER);
        root.add(footer, BorderLayout.SOUTH);
        return root;
    }

    private void refreshHistory() {
        if (historyModel == null) return;
        historyModel.setRowCount(0);
        for (int i = lookupHistory.size() - 1; i >= 0; i--) {
            Map<String, String> data = lookupHistory.get(i);
            historyModel.addRow(new Object[]{
                    valueOrDash(data.get("query")),
                    valueOrDash(data.get("country")),
                    valueOrDash(data.get("city")),
                    valueOrDash(data.get("isp")),
                    valueOrDash(data.get("lat")) + ", " + valueOrDash(data.get("lon"))
            });
        }
    }

    private void openSelectedHistory() {
        int selected = historyTable.getSelectedRow();
        if (selected < 0) {
            JOptionPane.showMessageDialog(this, "Select a history row first.");
            return;
        }
        int historyIndex = lookupHistory.size() - 1 - selected;
        if (historyIndex < 0 || historyIndex >= lookupHistory.size()) return;
        Map<String, String> data = lookupHistory.get(historyIndex);
        displayIpResults(valueOrDash(data.get("query")), data);
    }

    private void styleTable(JTable table) {
        table.setRowHeight(32);
        table.setFont(new Font("SansSerif", Font.PLAIN, 14));
        table.setBackground(BG_SEC);
        table.setForeground(SILVER);
        table.setGridColor(BORDER_COLOR);
        table.setSelectionBackground(GOLD_PRIMARY);
        table.setSelectionForeground(BG_MAIN);
        table.setFillsViewportHeight(true);
        table.setShowVerticalLines(false);
        table.setIntercellSpacing(new Dimension(0, 1));

        JTableHeader header = table.getTableHeader();
        header.setFont(new Font("SansSerif", Font.BOLD, 14));
        header.setBackground(BG_MAIN);
        header.setForeground(GOLD_PRIMARY);
        header.setPreferredSize(new Dimension(100, 36));

        table.setDefaultRenderer(Object.class, new DefaultTableCellRenderer() {
            @Override
            public Component getTableCellRendererComponent(JTable t, Object v, boolean isSel, boolean hasF, int r, int c) {
                Component comp = super.getTableCellRendererComponent(t, v, isSel, hasF, r, c);
                if (!isSel) {
                    comp.setBackground(r % 2 == 0 ? BG_SEC : BG_MAIN);
                    comp.setForeground(SILVER);
                }
                setBorder(new EmptyBorder(0, 15, 0, 15));
                return comp;
            }
        });
    }

    private void exportAsImage(JTable table) {
        JFileChooser chooser = new JFileChooser();
        chooser.setSelectedFile(new File("godfrey_report.png"));
        if (chooser.showSaveDialog(this) == JFileChooser.APPROVE_OPTION) {
            try {
                BufferedImage img = new BufferedImage(table.getWidth(), table.getHeight(), BufferedImage.TYPE_INT_RGB);
                Graphics2D g2 = img.createGraphics();
                g2.setColor(BG_SEC);
                g2.fillRect(0, 0, table.getWidth(), table.getHeight());
                table.paint(g2);
                g2.dispose();
                ImageIO.write(img, "png", chooser.getSelectedFile());
                JOptionPane.showMessageDialog(this, "Image exported successfully.");
            } catch (Exception ex) {
                JOptionPane.showMessageDialog(this, "Error: " + ex.getMessage());
            }
        }
    }

    private void exportAsJson() {
        JFileChooser chooser = new JFileChooser();
        chooser.setSelectedFile(new File("godfrey_report.json"));
        if (chooser.showSaveDialog(this) == JFileChooser.APPROVE_OPTION) {
            try (FileWriter fw = new FileWriter(chooser.getSelectedFile())) {
                fw.write("{\n");
                boolean first = true;
                for (Map.Entry<String, String> entry : currentIpResult.entrySet()) {
                    if (!first) fw.write(",\n");
                    fw.write("  " + jsonQuote(entry.getKey()) + ": " + jsonQuote(entry.getValue()));
                    first = false;
                }
                fw.write("\n}\n");
                JOptionPane.showMessageDialog(this, "JSON exported successfully.");
            } catch (Exception ex) {
                JOptionPane.showMessageDialog(this, "Error: " + ex.getMessage());
            }
        }
    }

    private void copyResultSummary() {
        if (currentIpResult.isEmpty()) return;
        StringBuilder summary = new StringBuilder();
        if (currentIpResult.containsKey("query")) {
            summary.append("IP Address: ").append(valueOrDash(currentIpResult.get("query"))).append('\n');
            summary.append("Location: ").append(valueOrDash(currentIpResult.get("city"))).append(", ")
                    .append(valueOrDash(currentIpResult.get("regionName"))).append(", ")
                    .append(valueOrDash(currentIpResult.get("country"))).append('\n');
            summary.append("ISP: ").append(valueOrDash(currentIpResult.get("isp"))).append('\n');
            summary.append("Coordinates: ").append(valueOrDash(currentIpResult.get("lat")))
                    .append(", ").append(valueOrDash(currentIpResult.get("lon")));
        } else {
            for (Map.Entry<String, String> entry : currentIpResult.entrySet()) {
                if (summary.length() > 0) summary.append('\n');
                summary.append(entry.getKey()).append(": ").append(entry.getValue());
            }
        }
        Toolkit.getDefaultToolkit().getSystemClipboard()
                .setContents(new java.awt.datatransfer.StringSelection(summary.toString()), null);
        JOptionPane.showMessageDialog(this, "Summary copied to clipboard.");
    }

    private String valueOrDash(String value) {
        return value == null || value.isEmpty() || "null".equalsIgnoreCase(value) ? "—" : value;
    }

    private String jsonQuote(String value) {
        if (value == null) return "\"\"";
        String escaped = value.replace("\\", "\\\\")
                .replace("\"", "\\\"")
                .replace("\b", "\\b")
                .replace("\f", "\\f")
                .replace("\n", "\\n")
                .replace("\r", "\\r")
                .replace("\t", "\\t");
        return "\"" + escaped + "\"";
    }

    private void exportAsCsv() {
        JFileChooser chooser = new JFileChooser();
        chooser.setSelectedFile(new File("godfrey_report.csv"));
        if (chooser.showSaveDialog(this) == JFileChooser.APPROVE_OPTION) {
            try (FileWriter fw = new FileWriter(chooser.getSelectedFile())) {
                fw.write("Attribute,Value\n");
                for (Map.Entry<String, String> entry : currentIpResult.entrySet()) {
                    fw.write(csvEscape(entry.getKey()) + "," + csvEscape(entry.getValue()) + "\n");
                }
                JOptionPane.showMessageDialog(this, "CSV exported successfully.");
            } catch (Exception ex) {
                JOptionPane.showMessageDialog(this, "Error: " + ex.getMessage());
            }
        }
    }

    private String csvEscape(String value) {
        if (value == null) return "\"\"";
        String escaped = value.replace("\"", "\"\"");
        if (escaped.indexOf(',') >= 0 || escaped.indexOf('"') >= 0
                || escaped.indexOf('\n') >= 0 || escaped.indexOf('\r') >= 0) {
            return "\"" + escaped + "\"";
        }
        return escaped;
    }

    private JButton createGoldButton(String text) {
        JButton btn = new JButton(text);
        btn.setFont(new Font("SansSerif", Font.BOLD, 14));
        btn.setBackground(GOLD_PRIMARY);
        btn.setForeground(BG_MAIN);
        btn.setFocusPainted(false);
        btn.setBorder(BorderFactory.createCompoundBorder(
                new LineBorder(GOLD_LIGHT, 1, true),
                new EmptyBorder(10, 25, 10, 25)));
        btn.setCursor(new Cursor(Cursor.HAND_CURSOR));
        return btn;
    }

    private JButton createSilverButton(String text) {
        JButton btn = new JButton(text);
        btn.setFont(new Font("SansSerif", Font.BOLD, 14));
        btn.setBackground(SILVER);
        btn.setForeground(BG_MAIN);
        btn.setFocusPainted(false);
        btn.setBorder(BorderFactory.createCompoundBorder(
                new LineBorder(Color.WHITE, 1, true),
                new EmptyBorder(10, 25, 10, 25)));
        btn.setCursor(new Cursor(Cursor.HAND_CURSOR));
        return btn;
    }

    public static void main(String[] args) {
        try {
            UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
        } catch (Exception ignored) {}
        SwingUtilities.invokeLater(() -> new MobileTrackingSystem());
    }
}