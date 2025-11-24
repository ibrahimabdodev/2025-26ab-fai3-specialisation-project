# Citrix Environment Setup - IT Meeting Preparation

## 1. Team Collaboration Options

### Option A: Concurrent User Sessions
- Request 2-3 additional Citrix licenses for simultaneous access
- Each team member gets individual login credentials
- **Best for:** Independent work on different tasks

### Option B: Session Sharing Technology
- Install screen sharing software (TeamViewer, Chrome Remote Desktop, or Windows Remote Desktop)
- One person drives, others observe/control remotely
- **Best for:** Collaborative debugging and pair programming

### Option C: Shared Network Drive + Coordination
- Mapped network drive accessible by all team members
- Scheduled access windows (2-3 hour blocks per person)
- **Best for:** File sharing with time-boxed individual work

## 2. GPU/CPU Heavy Tasks

### Option A: High-Performance Virtual Machine
- Request VM with dedicated GPU resources (if available)
- Minimum 16GB RAM, 8+ CPU cores
- **Ask specifically:** "Do you have GPU-enabled VMs for machine learning workloads?"

### Option B: Hybrid Approach
- Use Citrix for data access and light preprocessing
- Export cleaned datasets for local model training
- Import trained models back for deployment testing
- **Best for:** Working around computational limitations

### Option C: Cloud Integration
- Request access to Azure/AWS from within Citrix
- Use cloud compute for training, Citrix for data access
- **Ask:** "Can we access external cloud services for compute-intensive tasks?"

## 3. File Transfer Solutions

### Option A: Network Drive Mapping
- Shared drive accessible both inside and outside Citrix
- Set up folder structure: `/raw_data`, `/processed_data`, `/models`, `/outputs`
- **Most reliable for:** Large datasets and frequent transfers

### Option B: Secure File Transfer Protocol
- SFTP server or secure cloud storage integration
- **Ask:** "What's your approved method for moving files in/out of Citrix?"

### Option C: Email/SharePoint Integration
- For smaller files and reports
- Integration with existing TB systems
- **Best for:** Sharing results and documentation

## 4. Essential Software Installations

### Data Science Stack
- Python 3.9+ with pip/conda package manager
- Jupyter Notebook/Lab for interactive development
- VS Code or PyCharm for code development
- Git for version control

### ML/Analytics Libraries
- pandas, numpy, scikit-learn, matplotlib, seaborn
- xgboost, lightgbm for gradient boosting
- tensorflow/pytorch if GPU available
- **Ask:** "Can users install Python packages, or do you need to pre-install them?"

### Database Tools
- SQL Server Management Studio or equivalent
- Database drivers for your specific databases
- **Critical:** Direct database connectivity from Python

### Productivity Tools
- PDF parsing tools (Adobe Reader, PDFtk)
- Excel connectivity (openpyxl, xlrd libraries)
- Text editors for configuration files

## 5. Critical Questions to Ask

### Data Security & Compliance
- "What are the GDPR requirements for our data processing?"
- "Which fields can we store locally vs. must remain on server?"
- "Do you need audit logs of our data access?"

### Network & API Access
- "Can we access external APIs like RDW OpenData from Citrix?"
- "Are there firewall restrictions for downloading Python packages?"
- "Can we access GitHub or other code repositories?"

### Backup & Recovery
- "What's the backup policy for our work files?"
- "How do we recover if the VM crashes during model training?"
- "Can we get snapshots before major changes?"

### Performance Monitoring
- "How do we monitor resource usage to avoid affecting other users?"
- "Are there usage quotas or time limits we should know about?"

## 6. Fallback Plans to Discuss

### If GPU unavailable
- Strategy for model training on CPU-optimized algorithms
- Timeline adjustments for longer training periods

### If file transfer restricted
- Alternative methods for getting results to stakeholders
- Approval process for data exports

### If multiple users impossible
- Detailed scheduling system
- Handoff procedures between team members

## 7. Meeting Preparation Checklist

### Before the Meeting
- [ ] Test current Citrix functionality and document specific issues
- [ ] Prepare list of your team's technical backgrounds
- [ ] Estimate data volumes and computational requirements

### During the Meeting
- [ ] Ask about TB's preferred tools and existing licenses
- [ ] Understand their security policies before requesting exceptions
- [ ] Get contact info for follow-up technical issues

### Get in Writing
- [ ] Approved software installation list
- [ ] Data handling and export policies
- [ ] Timeline for implementing requested changes

## 8. Technical Requirements Summary

### Minimum VM Specifications
- **CPU:** 8+ cores
- **RAM:** 16GB minimum, 32GB preferred
- **Storage:** 500GB+ for data processing
- **GPU:** Dedicated GPU if available for ML training

### Network Requirements
- **External API access:** RDW OpenData, GitHub
- **Package installation:** pip/conda package downloads
- **File transfer:** Bidirectional file movement capabilities

### Software Installation Priorities
1. **Critical:** Python, Jupyter, database connectivity
2. **Important:** VS Code, Git, PDF tools
3. **Nice to have:** GPU-enabled ML frameworks

## 9. Security Considerations

### Data Classification
- Understand what data can leave Citrix environment
- Clarify pseudonymization requirements
- Define audit trail needs

### Access Controls
- Role-based permissions for team members
- Temporary vs. permanent access needs
- Session timeout policies

### Compliance Requirements
- GDPR data handling procedures
- TB internal security policies
- Academic project data usage agreements